import os
import json
from flask import request, abort
from functools import wraps
from urllib.request import urlopen
from jose import jwt
from dotenv import load_dotenv

load_dotenv()

AUTH0_DOMAIN = os.environ.get('AUTH0_DOMAIN')
ALGORITHMS = [os.environ.get('ALGORITHMS', 'RS256')]
API_AUDIENCE = os.environ.get('API_AUDIENCE')


#AuthError Exception Handling

class AuthError(Exception):
    def __init__(self, error, status_code):
        self.error = error
        self.status_code = status_code


# Validate Authorisation Bearer Token

def get_auth_token():
    auth = request.headers.get('Authorization', None)

    if not auth:
        raise AuthError({
                'code': 'authorization_header_missing',
                'description': 'Authorization header is expected.'
        }, 401)

    header_parts = auth.split()

    if header_parts[0].lower() != 'bearer':
        raise AuthError({
                'code': 'invalid_header',
                'description': 'Authorization header is missing Bearer.'
        }, 401)

    if len(header_parts) == 1:
        raise AuthError({
                'code': 'invalid_header',
                'description': 'Token not found.'
        }, 401)
    
    if len(header_parts) > 2:
        raise AuthError({
            'code': 'invalid_header',
            'description': 'Authorization header must be bearer token.'
        }, 401)    

    return header_parts[1]


# Permission Check

def check_permissions(permission, payload):
    if 'permissions' not in payload:
        raise AuthError({
                'code': 'invalid_claims',
                'description': 'Permissions heading missing from payload.'
        }, 400)

    if permission not in payload['permissions']:
        raise AuthError({
                'code': 'unauthorized',
                'description': 'Permissions not found.'
        }, 403)

    return True


# Verify JWT

def verify_decode_jwt(token):
    jsonurl = urlopen(f'https://{AUTH0_DOMAIN}/.well-known/jwks.json')    
    jwks = json.loads(jsonurl.read())

    try:
        unverified_header = jwt.get_unverified_header(token)

    except jwt.JWTError:
        raise AuthError({
                        'code': 'unverified_header',
                        'description': 'Unverified header.'
                    }, 401)

    rsa_key = {}

    if 'kid' not in unverified_header:
        raise AuthError({
            'code': 'invalid_header',
            'description': 'Authorization malformed.'
        }, 401)

    for key in jwks['keys']:
        if key['kid'] == unverified_header['kid']:
            rsa_key = {
                'kty': key['kty'],
                'kid': key['kid'],
                'use': key['use'],
                'n': key['n'],
                'e': key['e']
            }
    
    if rsa_key:
        try:
            payload = jwt.decode(
                token,
                rsa_key,
                algorithms=ALGORITHMS,
                audience=API_AUDIENCE,
                issuer=f'https://{AUTH0_DOMAIN}/'
            )
            return payload
        
        except jwt.ExpiredSignatureError:
            raise AuthError({
                'code': 'token_expired',
                'description': 'Token expired.'
            }, 401)
        except jwt.JWTClaimsError:
            raise AuthError({
                'code': 'invalid_claims',
                'description': 'Incorrect claims. Please, check the audience and issuer.'
            }, 401)
        except Exception:
            raise AuthError({
                'code': 'invalid_header',
                'description': 'Unable to parse authentication token.'
            }, 400)
    raise AuthError({
                'code': 'invalid_header',
                'description': 'Unable to find the appropriate key.'
            }, 401)


# Authorisation Wrapper

def requires_auth(permission=''):
    def requires_auth_decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            token = get_auth_token()
            payload = verify_decode_jwt(token)
            check_permissions(permission, payload)
            return f(payload, *args, **kwargs)
        return wrapper
    return requires_auth_decorator