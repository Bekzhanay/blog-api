from datetime import timedelta

USER_NAME_MAX_LENGTH = 50
USER_EMAIL_MAX_LENGTH = 254

ACCESS_TOKEN_LIFETIME = timedelta(minutes=15)
REFRESH_TOKEN_LIFETIME = timedelta(days=1)

ACCESS_TOKEN_HEADER = "X-Access-Token"
REFRESH_TOKEN_HEADER = "X-Refresh-Token"

INVALID_CREDENTIALS = "Invalid email or password."