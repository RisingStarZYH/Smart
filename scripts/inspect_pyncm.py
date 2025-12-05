import pyncm
from pyncm import apis
import time

# I need to check the source code or dir() because documentation might be outdated or I guessed the name wrong.
# Let's inspect apis.login

print("Inspect apis.login:")
print(dir(apis.login))

# Based on common Netease API naming:
# Maybe it's not LoginViaQrcode but the low level steps?
# pyncm usually has:
# GetQRKey -> /login/qr/key
# GetQRContent -> /login/qr/create
# CheckQRStatus -> /login/qr/check

# If pyncm wrappers are different, I'll use the raw request method or find the correct wrapper.
