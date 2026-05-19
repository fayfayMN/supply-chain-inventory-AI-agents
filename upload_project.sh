# upload_project.sh
#!/bin/bash

# --- CONFIGURE THESE VARIABLES ---
PROJECT_PATH="/home/gpu/.openclaw/workspace"
GITHUB_REMOTE_URL="git@github.com:<YOUR_GITHUB_USERNAME>/<REPO_NAME>.git" # <<< UPDATE THIS LINE

# --- EXECUTION ---
echo "========================================================="
echo " 🚀 Starting Project Upload Routine to GitHub 🚀"
echo "========================================================="

# 1. Navigate to the project directory
if [ ! -d "$PROJECT_PATH" ]; then
    echo "[ERROR] Directory not found at $PROJECT_PATH. Cannot proceed."
    exit 1
fi
cd "$PROJECT_PATH"

echo "[STEP 1/3] Initializing Git Repository..."
# This command attempts to initialize git and link the remote repository.
# NOTE: You MUST run the setup commands (git init, git remote add) manually the first time.
if [ ! -d .git ]; then
    echo "Directory is not yet a Git repository. Please run 'git init' manually first."
    exit 1
fi

# 2. Stage all current project files
echo "[STEP 2/3] Staging all updated project files..."
git add .

# 3. Commit the changes
COMMIT_MESSAGE="feat: Updated AI Governance System Architecture (State Machine, Audit, etc.). Reviewing final files."
git commit -m "$COMMIT_MESSAGE"

# 4. Push to GitHub
echo "[STEP 3/3] Pushing changes to GitHub repository: $GITHUB_REMOTE_URL"
# This requires SSH keys or proper credential helpers to be set up on the machine running this script.
git push origin main

if [ $? -eq 0 ]; then
    echo "========================================================="
    echo "✅ SUCCESS! Project successfully pushed to GitHub."
    echo "========================================================="
else
    echo "========================================================="
    echo "❌ FAILURE during push. Check your SSH keys, network connection, and if the remote URL is correct."
    echo "========================================================="
fi