"""
SecurityScan Pro - Production Ready
Enhanced with real scanning engine
"""

import sys
sys.path.insert(0, '/root/.openclaw/workspace/coyote-scanner')

from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List
import uuid
import os
import jwt
import subprocess
import shutil
import tempfile
import re
from datetime import datetime, timedelta
from pathlib import Path
import stripe

# Import coyote scanner
try:
    sys.path.insert(0, '/root/.openclaw/workspace/securityscan-pro/coyote-scanner')
    from coyote.scanner import run_scan
    from coyote.config import load_config
    COYOTE_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Coyote scanner not available: {e}")
    COYOTE_AVAILABLE = False

# Initialize Stripe
stripe.api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_placeholder')
STRIPE_PUBLISHABLE_KEY = os.getenv('STRIPE_PUBLISHABLE_KEY', 'pk_test_placeholder')

app = FastAPI(title="SecurityScan Pro", version="2.0.0")

# Database (use PostgreSQL in production)
scans_db = {}
users_db = {}

# Pricing config
PRICING = {
    "free": {"scans": 3, "price": 0, "name": "Free"},
    "pro": {"scans": 1000, "price": 8500, "name": "Pro"},  # $85
    "enterprise": {"scans": 10000, "price": 75000, "name": "Enterprise"}  # $750
}

class ScanRequest(BaseModel):
    repo_url: Optional[str] = None
    email: str
    scan_type: str = "full"

class User(BaseModel):
    email: str
    plan: str = "free"
    scans_used: int = 0
    scans_remaining: int = 3

# ========== PAGES ==========

@app.get("/", response_class=HTMLResponse)
async def home():
    return """
<!DOCTYPE html>
<html>
<head>
    <title>SecurityScan Pro - Pricing</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
        }
        .container { max-width: 1200px; margin: 0 auto; padding: 60px 20px; }
        .hero { text-align: center; margin-bottom: 60px; }
        .hero h1 { font-size: 3.5rem; margin-bottom: 20px; background: linear-gradient(135deg, #667eea, #764ba2); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .hero p { font-size: 1.3rem; opacity: 0.8; }
        
        .pricing-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 30px;
            margin-top: 40px;
        }
        
        .pricing-card {
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 20px;
            padding: 40px;
            text-align: center;
            transition: transform 0.3s, box-shadow 0.3s;
        }
        .pricing-card:hover { transform: translateY(-10px); box-shadow: 0 20px 60px rgba(102,126,234,0.3); }
        .pricing-card.featured { border-color: #667eea; background: rgba(102,126,234,0.1); }
        
        .plan-name { font-size: 1.5rem; font-weight: 700; margin-bottom: 10px; }
        .plan-price { font-size: 3rem; font-weight: 800; margin-bottom: 20px; }
        .plan-price span { font-size: 1rem; opacity: 0.6; }
        
        .features { list-style: none; margin: 30px 0; }
        .features li { padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.05); }
        .features li:last-child { border-bottom: none; }
        
        .btn {
            display: inline-block;
            width: 100%;
            padding: 16px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 12px;
            font-size: 18px;
            font-weight: 600;
            cursor: pointer;
            text-decoration: none;
        }
        .btn-outline {
            background: transparent;
            border: 2px solid #667eea;
        }
        
        .badge {
            display: inline-block;
            background: linear-gradient(135deg, #667eea, #764ba2);
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.8rem;
            margin-bottom: 15px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="hero">
            <h1>🔒 SecurityScan Pro</h1>
            <p>AI-powered security scanning for modern development teams</p>
        </div>
        
        <div class="pricing-grid">
            <div class="pricing-card">
                <div class="plan-name">Free</div>
                <div class="plan-price">$0 <span>/month</span></div>
                <ul class="features">
                    <li>✓ 3 scans per month</li>
                    <li>✓ Secrets detection</li>
                    <li>✓ Basic reports</li>
                    <li>✓ Email notifications</li>
                </ul>
                <a href="/scan" class="btn btn-outline">Get Started Free</a>
            </div>
            
            <div class="pricing-card featured">
                <div class="badge">Most Popular</div>
                <div class="plan-name">Pro</div>
                <div class="plan-price">$85 <span>/month</span></div>
                <ul class="features">
                    <li>✓ 1000 credits per month</li>
                    <li>✓ Secrets + Dependencies</li>
                    <li>✓ AI Agent security</li>
                    <li>✓ Priority support</li>
                    <li>✓ API access</li>
                </ul>
                <a href="/checkout?plan=pro" class="btn">Start Pro Trial</a>
            </div>
            
            <div class="pricing-card">
                <div class="plan-name">Enterprise</div>
                <div class="plan-price">$750 <span>/month</span></div>
                <ul class="features">
                    <li>✓ 10000 credits per month</li>
                    <li>✓ Everything in Pro</li>
                    <li>✓ Custom integrations</li>
                    <li>✓ Dedicated support</li>
                    <li>✓ SLA guarantee</li>
                </ul>
                <a href="/checkout?plan=enterprise" class="btn btn-outline">Contact Sales</a>
            </div>
        </div>
    </div>
</body>
</html>
"""

@app.get("/scan", response_class=HTMLResponse)
async def scan_page():
    return """
<!DOCTYPE html>
<html>
<head>
    <title>SecurityScan Pro - Scan</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
        }
        .container { max-width: 900px; margin: 0 auto; padding: 60px 20px; }
        .card {
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 16px;
            padding: 40px;
        }
        .form-group { margin-bottom: 24px; }
        label { display: block; margin-bottom: 8px; font-weight: 500; }
        input, select {
            width: 100%;
            padding: 14px 18px;
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 8px;
            background: rgba(0,0,0,0.3);
            color: #fff;
            font-size: 16px;
        }
        button {
            width: 100%;
            padding: 16px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 18px;
            font-weight: 600;
            cursor: pointer;
        }
        .result { margin-top: 30px; padding: 20px; background: rgba(0,0,0,0.3); border-radius: 8px; display: none; }
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <h2 style="margin-bottom: 30px;">🔍 Start Security Scan</h2>
            <form id="scanForm">
                <div class="form-group">
                    <label>Email</label>
                    <input type="email" id="email" placeholder="your@email.com" required>
                </div>
                <div class="form-group">
                    <label>Repository URL</label>
                    <input type="url" id="repoUrl" placeholder="https://github.com/user/repo" required>
                </div>
                <div class="form-group">
                    <label>Scan Type</label>
                    <select id="scanType">
                        <option value="full">Full Security Scan</option>
                        <option value="secrets">Secrets Only</option>
                        <option value="deps">Dependencies</option>
                        <option value="agents">AI Agents</option>
                    </select>
                </div>
                <button type="submit">Start Scan</button>
            </form>
            <div id="result" class="result"></div>
        </div>
    </div>
    <script>
        document.getElementById('scanForm').onsubmit = async (e) => {
            e.preventDefault();
            const result = document.getElementById('result');
            result.style.display = 'block';
            result.innerHTML = '<p>🔄 Starting scan...</p>';
            
            const response = await fetch('/api/scan', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    email: document.getElementById('email').value,
                    repo_url: document.getElementById('repoUrl').value,
                    scan_type: document.getElementById('scanType').value
                })
            });
            
            const data = await response.json();
            const scanId = data.scan_id;
            
            result.innerHTML = `<p>🔄 Scan started! ID: ${scanId}</p><p id="status">Status: pending...</p>`;
            
            // Poll for status
            const checkStatus = async () => {
                const statusResponse = await fetch(`/api/scan/${scanId}`);
                const statusData = await statusResponse.json();
                
                document.getElementById('status').textContent = `Status: ${statusData.status}`;
                
                if (statusData.status === 'completed') {
                    const findings = statusData.result;
                    result.innerHTML = `
                        <p>✅ Scan completed!</p>
                        <p>Total findings: ${findings.total_findings}</p>
                        <p>🔴 High: ${findings.high_count} | 🟠 Medium: ${findings.medium_count} | 🟢 Low: ${findings.low_count}</p>
                        <p><a href="/report/${scanId}" target="_blank" style="color: #667eea;">📄 View Full Report</a></p>
                    `;
                } else if (statusData.status === 'failed') {
                    result.innerHTML = `<p>❌ Scan failed: ${statusData.error || 'Unknown error'}</p>`;
                } else {
                    setTimeout(checkStatus, 2000);
                }
            };
            
            setTimeout(checkStatus, 2000);
        };
    </script>
</body>
</html>
"""

# ========== API ENDPOINTS ==========

@app.post("/api/scan")
async def create_scan(request: ScanRequest, background_tasks: BackgroundTasks):
    scan_id = str(uuid.uuid4())[:8]
    
    # Check user limits
    user = users_db.get(request.email)
    if not user:
        users_db[request.email] = {"plan": "free", "scans_used": 0, "scans_remaining": 3}
        user = users_db[request.email]
    
    if user["scans_remaining"] <= 0:
        raise HTTPException(status_code=403, detail="Scan limit exceeded. Upgrade your plan.")
    
    # Deduct scan
    user["scans_used"] += 1
    user["scans_remaining"] -= 1
    
    # Initialize scan record
    scans_db[scan_id] = {
        "scan_id": scan_id,
        "email": request.email,
        "repo_url": request.repo_url,
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }
    
    # Start background scan
    if request.repo_url:
        background_tasks.add_task(run_scan_task, scan_id, request.repo_url, request.scan_type)
    
    return {"scan_id": scan_id, "status": "pending"}

# ========== STRIPE PAYMENT ==========

@app.get("/checkout")
async def checkout_page(plan: str = "pro"):
    if plan not in PRICING:
        plan = "pro"
    
    return f"""
<!DOCTYPE html>
<html>
<head>
    <title>Checkout - SecurityScan Pro</title>
    <script src="https://js.stripe.com/v3/"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .checkout-box {{
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 20px;
            padding: 50px;
            max-width: 500px;
            width: 90%;
            text-align: center;
        }}
        .plan-name {{ font-size: 2rem; margin-bottom: 10px; }}
        .plan-price {{ font-size: 3rem; font-weight: 800; margin-bottom: 30px; color: #667eea; }}
        #payment-form {{ margin-top: 30px; }}
        #card-element {{ background: rgba(0,0,0,0.3); padding: 15px; border-radius: 8px; margin-bottom: 20px; }}
        button {{
            width: 100%;
            padding: 16px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 18px;
            font-weight: 600;
            cursor: pointer;
        }}
        #error-message {{ color: #ef4444; margin-top: 10px; }}
    </style>
</head>
<body>
    <div class="checkout-box">
        <div class="plan-name">{PRICING[plan]['name']} Plan</div>
        <div class="plan-price">${PRICING[plan]['price']/100:.0f}<span style="font-size:1rem">/month</span></div>
        
        <form id="payment-form">
            <div id="card-element"></div>
            <div id="error-message"></div>
            <button type="submit">Subscribe Now</button>
        </form>
    </div>
    
    <script>
        const stripe = Stripe('{STRIPE_PUBLISHABLE_KEY}');
        const elements = stripe.elements();
        const card = elements.create('card', {{style: {{base: {{color: '#fff'}}}}}});
        card.mount('#card-element');
        
        document.getElementById('payment-form').onsubmit = async (e) => {{
            e.preventDefault();
            const {{error, paymentMethod}} = await stripe.createPaymentMethod({{
                type: 'card',
                card: card
            }});
            
            if (error) {{
                document.getElementById('error-message').textContent = error.message;
            }} else {{
                // Send to server
                const response = await fetch('/api/create-subscription', {{
                    method: 'POST',
                    headers: {{'Content-Type': 'application/json'}},
                    body: JSON.stringify({{payment_method: paymentMethod.id, plan: '{plan}', email: ''}})
                }});
                const result = await response.json();
                if (result.success && result.redirect_url) {{
                    window.location = result.redirect_url;
                }} else {{
                    document.getElementById('error-message').textContent = result.error || 'Payment failed';
                }}
            }}
        }};
    </script>
</body>
</html>
"""

@app.post("/api/create-subscription")
async def create_subscription(request: Request):
    """调用CodeGuard Worker创建Stripe Checkout"""
    data = await request.json()
    plan = data.get('plan', 'pro')
    
    # 调用CodeGuard Worker API
    try:
        response = requests.post(
            'https://codeguard-ai-prod.yhongwb.workers.dev/api/checkout',
            json={
                'package': plan,
                'email': data.get('email', ''),
                'method': 'stripe'
            },
            timeout=30
        )
        result = response.json()
        
        if result.get('url'):
            return {"success": True, "redirect_url": result['url']}
        else:
            return {"success": False, "error": "Failed to create checkout"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/success")
async def success_page(plan: str = "pro"):
    return f"""
<!DOCTYPE html>
<html>
<head>
    <title>Success! - SecurityScan Pro</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
        }}
        .success-box {{
            background: rgba(255,255,255,0.05);
            border: 1px solid #22c55e;
            border-radius: 20px;
            padding: 60px;
            max-width: 500px;
        }}
        .icon {{ font-size: 4rem; margin-bottom: 20px; }}
        h1 {{ margin-bottom: 15px; }}
        p {{ opacity: 0.8; margin-bottom: 30px; }}
        a {{
            display: inline-block;
            padding: 16px 32px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border-radius: 8px;
            text-decoration: none;
            font-weight: 600;
        }}
    </style>
</head>
<body>
    <div class="success-box">
        <div class="icon">🎉</div>
        <h1>Welcome to {plan.title()}!</h1>
        <p>Your subscription is active. Start scanning your code now!</p>
        <a href="/scan">Start Scanning</a>
    </div>
</body>
</html>
"""

# ========== SCANNING ENGINE ==========

def download_github_repo(repo_url: str) -> Optional[Path]:
    """Download GitHub repository to temporary directory"""
    # Extract owner/repo from URL
    # Supports: https://github.com/owner/repo or owner/repo
    patterns = [
        r'github\.com/([^/]+/[^/]+)',
        r'^([^/]+/[^/]+)$'
    ]
    
    repo_path = None
    for pattern in patterns:
        match = re.search(pattern, repo_url)
        if match:
            repo_path = match.group(1)
            break
    
    if not repo_path:
        return None
    
    # Remove .git suffix if present
    repo_path = repo_path.replace('.git', '')
    
    # Create temp directory
    temp_dir = Path(tempfile.mkdtemp(prefix="securityscan_"))
    
    try:
        # Clone repository
        clone_url = f"https://github.com/{repo_path}.git"
        result = subprocess.run(
            ["git", "clone", "--depth", "1", clone_url, str(temp_dir / "repo")],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode == 0:
            return temp_dir / "repo"
        else:
            # Try downloading archive as fallback
            return download_archive(repo_path, temp_dir)
            
    except Exception as e:
        print(f"Error cloning repo: {e}")
        return None


def download_archive(repo_path: str, temp_dir: Path) -> Optional[Path]:
    """Download repo as archive"""
    import requests
    
    archive_url = f"https://github.com/{repo_path}/archive/refs/heads/main.tar.gz"
    
    try:
        response = requests.get(archive_url, timeout=60, stream=True)
        if response.status_code != 200:
            # Try master branch
            archive_url = f"https://github.com/{repo_path}/archive/refs/heads/master.tar.gz"
            response = requests.get(archive_url, timeout=60, stream=True)
        
        if response.status_code == 200:
            # Save archive
            archive_path = temp_dir / "archive.tar.gz"
            with open(archive_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # Extract
            import tarfile
            with tarfile.open(archive_path, "r:gz") as tar:
                tar.extractall(temp_dir)
            
            # Find extracted directory
            extracted_dirs = [d for d in temp_dir.iterdir() if d.is_dir() and d.name != 'archive.tar.gz']
            if extracted_dirs:
                return extracted_dirs[0]
                
    except Exception as e:
        print(f"Error downloading archive: {e}")
    
    return None


def perform_scan(repo_path: Path, scan_type: str = "full") -> dict:
    """Perform actual security scan using coyote scanner"""
    
    if not COYOTE_AVAILABLE:
        return {
            "status": "error",
            "error": "Scanner engine not available",
            "findings": [],
            "total_findings": 0
        }
    
    try:
        # Run coyote scan
        from coyote.scanner import run_scan
        from coyote.config import load_config
        
        config = load_config(None)  # Use default config
        result = run_scan(str(repo_path), config)
        
        # Convert findings to serializable format
        findings = []
        for finding in result.findings:
            findings.append({
                "id": finding.finding_id,
                "severity": finding.severity.value if hasattr(finding.severity, 'value') else str(finding.severity),
                "category": finding.category,
                "title": finding.title,
                "file_path": finding.file_path,
                "line_number": finding.line_number,
                "evidence": finding.matched_value[:200] if finding.matched_value else "",
                "remediation": finding.remediation
            })
        
        return {
            "status": "completed",
            "total_findings": len(findings),
            "high_count": result.high_count,
            "medium_count": result.medium_count,
            "low_count": result.low_count,
            "files_scanned": result.files_scanned,
            "files_skipped": result.files_skipped,
            "findings": findings
        }
        
    except Exception as e:
        print(f"Scan error: {e}")
        import traceback
        traceback.print_exc()
        
        return {
            "status": "error",
            "error": str(e),
            "findings": [],
            "total_findings": 0
        }


def generate_scan_report(scan_result: dict, scan_id: str, repo_url: str) -> str:
    """Generate HTML report for scan results"""
    
    findings = scan_result.get("findings", [])
    
    # Build findings table
    findings_html = ""
    for f in findings[:50]:  # Show first 50
        severity_color = {
            "high": "#dc3545",
            "medium": "#fd7e14", 
            "low": "#28a745"
        }.get(f["severity"].lower(), "#6c757d")
        
        findings_html += f"""
        <tr>
            <td style="color: {severity_color}; font-weight: bold;">{f['severity'].upper()}</td>
            <td>{f['category']}</td>
            <td>{f['title']}</td>
            <td>{f['file_path']}:{f['line_number']}</td>
            <td><pre>{f['evidence'][:100]}</pre></td>
        </tr>
        """
    
    if not findings:
        findings_html = "<tr><td colspan='5' style='text-align:center; padding: 40px;'>✅ No vulnerabilities found!</td></tr>"
    
    risk_score = min(100, scan_result.get("high_count", 0) * 10 + scan_result.get("medium_count", 0) * 5)
    risk_color = "#dc3545" if risk_score >= 50 else "#fd7e14" if risk_score >= 25 else "#28a745"
    
    return f"""
<!DOCTYPE html>
<html>
<head>
    <title>Security Scan Report - {scan_id}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; margin: 0; padding: 40px 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 40px; border-radius: 16px; box-shadow: 0 4px 20px rgba(0,0,0,0.1); }}
        h1 {{ color: #1a1a2e; margin-bottom: 10px; }}
        .subtitle {{ color: #666; margin-bottom: 30px; }}
        .summary {{ display: flex; gap: 20px; margin: 30px 0; }}
        .stat-box {{ background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 20px; border-radius: 12px; text-align: center; flex: 1; }}
        .stat-number {{ font-size: 36px; font-weight: bold; }}
        .stat-label {{ opacity: 0.9; }}
        .risk-score {{ font-size: 48px; font-weight: bold; text-align: center; margin: 20px 0; color: {risk_color}; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 30px; }}
        th {{ background: #1a1a2e; color: white; padding: 12px; text-align: left; }}
        td {{ padding: 10px; border-bottom: 1px solid #eee; }}
        pre {{ margin: 0; background: #f5f5f5; padding: 5px; font-size: 12px; overflow-x: auto; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔒 Security Scan Report</h1>
        <p class="subtitle">Repository: {repo_url}<br>Scan ID: {scan_id}<br>Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <div class="risk-score" style="color: {risk_color};">
            Risk Score: {risk_score}/100
        </div>
        
        <div class="summary">
            <div class="stat-box">
                <div class="stat-number">{scan_result.get('total_findings', 0)}</div>
                <div class="stat-label">Total Findings</div>
            </div>
            <div class="stat-box">
                <div class="stat-number" style="color: #ff6b6b;">{scan_result.get('high_count', 0)}</div>
                <div class="stat-label">High Severity</div>
            </div>
            <div class="stat-box">
                <div class="stat-number" style="color: #ffa500;">{scan_result.get('medium_count', 0)}</div>
                <div class="stat-label">Medium Severity</div>
            </div>
            <div class="stat-box">
                <div class="stat-number" style="color: #28a745;">{scan_result.get('low_count', 0)}</div>
                <div class="stat-label">Low Severity</div>
            </div>
        </div>
        
        <h2>Findings</h2>
        <table>
            <tr>
                <th>Severity</th>
                <th>Category</th>
                <th>Title</th>
                <th>Location</th>
                <th>Evidence</th>
            </tr>
            {findings_html}
        </table>
        
        {f"<p style='margin-top: 20px; color: #666;'>... and {len(findings) - 50} more findings</p>" if len(findings) > 50 else ""}
    </div>
</body>
</html>
    """


# ========== BACKGROUND SCAN TASK ==========

def run_scan_task(scan_id: str, repo_url: str, scan_type: str):
    """Run scan in background"""
    print(f"[{scan_id}] Starting scan of {repo_url}")
    
    scans_db[scan_id]["status"] = "downloading"
    
    # Download repository
    repo_path = download_github_repo(repo_url)
    
    if not repo_path:
        scans_db[scan_id]["status"] = "failed"
        scans_db[scan_id]["error"] = "Failed to download repository"
        return
    
    scans_db[scan_id]["status"] = "scanning"
    
    # Perform scan
    result = perform_scan(repo_path, scan_type)
    
    # Update scan record
    scans_db[scan_id]["status"] = result["status"]
    scans_db[scan_id]["result"] = result
    scans_db[scan_id]["completed_at"] = datetime.now().isoformat()
    
    # Generate report
    report_html = generate_scan_report(result, scan_id, repo_url)
    scans_db[scan_id]["report_html"] = report_html
    
    # Cleanup
    try:
        shutil.rmtree(repo_path.parent, ignore_errors=True)
    except:
        pass
    
    print(f"[{scan_id}] Scan completed: {result['total_findings']} findings")


# ========== API ENDPOINTS ==========

@app.post("/api/scan")
async def create_scan(request: ScanRequest, background_tasks: BackgroundTasks):
    scan_id = str(uuid.uuid4())[:8]
    
    # Check user limits
    user = users_db.get(request.email)
    if not user:
        users_db[request.email] = {"plan": "free", "scans_used": 0, "scans_remaining": 3}
        user = users_db[request.email]
    
    if user["scans_remaining"] <= 0:
        raise HTTPException(status_code=403, detail="Scan limit exceeded. Upgrade your plan.")
    
    # Deduct scan
    user["scans_used"] += 1
    user["scans_remaining"] -= 1
    
    # Initialize scan record
    scans_db[scan_id] = {
        "scan_id": scan_id,
        "email": request.email,
        "repo_url": request.repo_url,
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }
    
    # Start background scan
    if request.repo_url:
        background_tasks.add_task(run_scan_task, scan_id, request.repo_url, request.scan_type)
    
    return {"scan_id": scan_id, "status": "pending"}

@app.get("/api/scan/{scan_id}")
async def get_scan(scan_id: str):
    if scan_id not in scans_db:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    scan = scans_db[scan_id]
    
    # Return scan info with result if available
    response = {
        "scan_id": scan["scan_id"],
        "status": scan["status"],
        "repo_url": scan.get("repo_url"),
        "created_at": scan["created_at"],
        "completed_at": scan.get("completed_at")
    }
    
    if "result" in scan:
        response["result"] = {
            "total_findings": scan["result"].get("total_findings", 0),
            "high_count": scan["result"].get("high_count", 0),
            "medium_count": scan["result"].get("medium_count", 0),
            "low_count": scan["result"].get("low_count", 0)
        }
    
    if "error" in scan:
        response["error"] = scan["error"]
    
    return response

@app.get("/report/{scan_id}", response_class=HTMLResponse)
async def view_report(scan_id: str):
    """View scan report"""
    if scan_id not in scans_db:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    scan = scans_db[scan_id]
    
    if "report_html" in scan:
        return scan["report_html"]
    
    # Report not ready yet
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Scan in Progress</title>
        <style>
            body {{ font-family: -apple-system, sans-serif; display: flex; align-items: center; justify-content: center; min-height: 100vh; margin: 0; background: #f5f5f5; }}
            .box {{ background: white; padding: 40px; border-radius: 16px; text-align: center; }}
            .spinner {{ font-size: 48px; animation: spin 1s linear infinite; }}
            @keyframes spin {{ 0% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(360deg); }} }}
        </style>
    </head>
    <body>
        <div class="box">
            <div class="spinner">🔄</div>
            <h1>Scan in Progress</h1>
            <p>Status: {scan['status']}</p>
            <p>Please refresh in a few seconds...</p>
        </div>
    </body>
    </html>
    """

# ========== WEBHOOK ==========

@app.post("/webhook")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get('stripe-signature')
    
    # In production, verify signature and process events
    return {"status": "received"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
