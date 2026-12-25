# Setup (5 minutes)

1. On GitHub create a **public repo named exactly your username** (e.g. `neevbuilds/neevbuilds`). Its README shows on your profile.
2. Upload every file from this folder, keeping the structure, and add a **square photo** as `assets/avatar.png`
   (a high-contrast headshot with a plain background pixelates best).
3. Edit `CONFIG` at the top of `generate.py`: username, display_name (big pixel letters), tagline, location, stack.
4. Edit `README.md`: the git-log lines, projects, links (replace USERNAME / YOURHANDLE).
5. Repo → **Actions** tab → *Update profile SVGs* → **Run workflow**. It regenerates the SVGs with your real stats,
   then refreshes twice a day.

Optional: to include private-repo contributions, create a classic PAT with `read:user` + `repo`
and save it as repo secret `GH_PAT`.

Preview locally: `pip install pillow && python generate.py --demo`
