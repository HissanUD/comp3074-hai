#!/bin/bash
# Double-click launcher for macOS: sets up the chatbot the first time, then starts it.

cd "$(dirname "$0")"
echo "Wardrobe chatbot"
echo

# Python 3 must be installed (python.org). On a Mac without it, python3 may only be a stub that can't run code.
if ! python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >/dev/null 2>&1; then
    echo "Python 3.9 or newer is needed."
    echo "Install it from https://www.python.org/downloads/ and then double-click start.command again."
    read -p "Press Enter to close."
    exit 1
fi

# First run only: a private Python environment for the chatbot, with its libraries.
# The marker file means setup finished, so a failed setup is retried next time.
if [ ! -f ".venv-chatbot/.installed" ]; then
    echo "First run: setting up. This takes a few minutes and needs internet."
    rm -rf .venv-chatbot
    python3 -m venv .venv-chatbot || { echo "Setup failed (creating the environment)."; read -p "Press Enter to close."; exit 1; }
    .venv-chatbot/bin/python -m pip install --quiet --upgrade pip
    .venv-chatbot/bin/python -m pip install --quiet -r requirements.txt certifi \
        || { echo "Setup failed (installing the libraries). Check your internet and try again."; read -p "Press Enter to close."; exit 1; }
    touch .venv-chatbot/.installed
    echo "Setup done."
    echo
fi

# Python from python.org on a Mac often can't verify HTTPS certificates, which stops NLTK downloading its data.
# certifi's certificate bundle fixes that.
export SSL_CERT_FILE="$(.venv-chatbot/bin/python -m certifi)"

.venv-chatbot/bin/python chatbot/chatbot.py

echo
read -p "Chat closed. Press Enter to close this window."
