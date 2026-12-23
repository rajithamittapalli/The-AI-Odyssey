# PythonAnywhere WSGI file for The AI Odyssey LMS.
#
# Copy everything below into the WSGI configuration file that PythonAnywhere
# shows on its "Web" tab, replacing what is already there. Then:
#   1. Replace YOUR-USERNAME with your PythonAnywhere username (2 places).
#   2. Replace CHOOSE-A-SECRET-SETUP-CODE with a code only you know.
#      The site asks for it once, when you create the teacher account.
# Do NOT upload your real setup code to GitHub: it lives only on PythonAnywhere.

import os
import sys

project_home = "/home/YOUR-USERNAME/The-AI-Odyssey"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.environ["LMS_SETUP_CODE"] = "CHOOSE-A-SECRET-SETUP-CODE"

from app import app as application  # noqa: E402
