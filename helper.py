import random
import string, hmac, hashlib, base64, json

def compose_jwt(payload: dict, header: dict = {}, secret: bytes = None):

    if not header:
        header = {"alg": "HS256", "typ": "JWT"}

    j_header = json.dumps(header, separators=(',', ':'))
    j_payload = json.dumps(payload, separators=(',', ':'))
    
    b_header = base64.urlsafe_b64encode(j_header.encode("utf-8")).decode('ascii').rstrip('=')
    b_payload = base64.urlsafe_b64encode(j_payload.encode("utf-8")).decode('ascii').rstrip('=')

    body = b_header + '.' + b_payload
    return body + '.' + get_signature(body.encode(), secret, header.get("alg", "HS256"))

def compose_nested_jwt(inner_jwt: str, payload: dict = {}, secret: bytes = None):

    header = {
        "alg": "HS256",
        "typ": "JWT",
        "cty": "JWT"
    }
 
    outer_payload = {"wrapped": inner_jwt} 
    return compose_jwt(outer_payload, header=header, secret=secret)

def get_signature(data:bytes, secret:bytes|None=None, alg:str="HS256", form:str="base64url") :
    if secret is None :
        secret = "secret".encode()

    modes = {"HS256": hashlib.sha256, "HS384": hashlib.sha384, "HS512": hashlib.sha512}
    if alg not in modes:
        raise ValueError(f"get_signature error: alg '{alg}' not defined")

    h = hmac.new(secret, data, modes[alg])

    if form == "base64url" :
        return base64.urlsafe_b64encode(h.digest()).decode('ascii').rstrip('=')
    elif form == "hex" :
        return h.digest().hex()
    else :
        return base64.b64encode(h.digest()).decode('ascii')

def generate_salt(length:int=16) -> str :
    symbols = string.ascii_letters + string.digits
    return ''.join(random.choice(symbols) for _ in range(length))