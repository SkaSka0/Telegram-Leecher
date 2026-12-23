"""Fixed limits shared across modules, or changed temporarily during testing.

State that changes at runtime belongs in variables.py. A value used in only
one place stays next to the code that uses it. This module imports nothing.
"""

# Files above this size are split before upload. Tests lower it temporarily.
SPLIT_SIZE_MB = 1800
SPLIT_SIZE_BYTES = SPLIT_SIZE_MB * 1024 * 1024
TG_MAX_BYTES = 2000 * 1024 * 1024  # Telegram max file size for uploads
