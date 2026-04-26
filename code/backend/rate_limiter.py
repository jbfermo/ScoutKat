# Rate limiter configuration

from slowapi import Limiter
from slowapi.util import get_remote_address

# initialize rate limiter (50 requests per minute per IP)
limiter = Limiter(key_func=get_remote_address)
