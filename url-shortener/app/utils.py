
import re
import string
import random

def is_valid_url(url):
    # Basic URL validation
    regex = re.compile(
        r'^(https?://)'  # http:// or https://
        r'([\w.-]+)'    # domain
        r'([:/?#=&%\w.-]*)$', re.IGNORECASE)
    return re.match(regex, url) is not None

def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))