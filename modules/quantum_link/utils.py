import json
from shlex import quote

def generate_curl(method, url, headers=None, body=None):
    """
    生成 cURL 命令
    """
    parts = ["curl"]
    
    # Method
    parts.append(f"-X {method}")
    
    # Headers
    if headers:
        for k, v in headers.items():
            parts.append(f"-H {quote(f'{k}: {v}')}")
            
    # Body
    if body:
        if isinstance(body, dict):
            body_str = json.dumps(body)
            parts.append(f"-d {quote(body_str)}")
        elif isinstance(body, str) and body.strip():
            parts.append(f"-d {quote(body)}")
            
    # URL
    parts.append(quote(url))
    
    return " ".join(parts)
