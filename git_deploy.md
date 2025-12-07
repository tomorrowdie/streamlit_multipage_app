# Task: Push Current App to GitHub

The user wants to back up the current working version of the Streamlit App to GitHub. The local version is the "Master" version, and we want to push it to the repository.

## Context
* **Root Directory:** `streamlit_multipage_app/`
* **Goal:** Commit all changes and push to the remote repository.

## Job #1: Git Operations

**Execute the following commands in the terminal:**

1.  **Check Status:**
    * Run `git status` to see the current state.

2.  **Add All Changes:**
    * Run `git add .` to stage all new files (including the new `views/ai_oracle.py` and `requirements.txt`).

3.  **Commit:**
    * Run `git commit -m "Major Update: Added AI Oracle, Global API Key, and Fixed Navigation"`.
    * *Note: If git says "nothing to commit", proceed to the next step.*

4.  **Check Remote:**
    * Run `git remote -v`.
    * **Scenario A:** If you see `origin` pointing to your GitHub repo (e.g., `tomorrowdie/amazon-data-studio.git`), proceed to Step 5.
    * **Scenario B:** If there is NO remote, stop and ask the user: "Please provide the GitHub Repository URL."

5.  **Push to GitHub:**
    * Run `git push origin main` (or `master` depending on the branch name).
    * **Critical Conflict Handling:** If the push is rejected because the remote contains work that you do not have locally (diverged history), and you want your LOCAL version to be the new source of truth:
        * Ask the user: "Remote is different. Do you want to force overwrite GitHub with your local version?"
        * If yes, run `git push origin main --force`.

## Job #2: Confirmation
* Once pushed, print a success message: "✅ Code successfully pushed to GitHub! You can now view it online."