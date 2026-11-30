"""Shared test setup.

Tests always run the browser headless, whatever the local .env says (it may turn headless
off for demonstrations), so a test run never opens windows on the developer's screen.
Environment variables take precedence over the .env file in the settings.
"""

import os

os.environ["VANGUARD_HEADLESS"] = "true"
