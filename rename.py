import hashlib, json, os

FOLDERS = ["Music", "Openings", "Roflan", "Skrimers", "Gachi"]

names = {}
if os.path.exists("names.json"):
    with open("names.json", encoding="utf-8-sig") as f:
        names = json.load(f)

count = 0
for folder in FOLDERS:
    if not os.path.isdir(folder):
        continue
    for old in sorted(os.listdir(folder)):
        if not old.lower().endswith(".mp3"):
            continue
        new = hashlib.sha1(old.encode("utf-8")).hexdigest()[:8] + ".mp3"
        stem = old[:-4]
        if len(stem) == 8 and all(c in "0123456789abcdef" for c in stem):
            continue  # уже переименован
        title = names.pop(folder + "/" + old, None) or names.pop(old, None) or stem
        names[folder + "/" + new] = title
        os.rename(os.path.join(folder, old), os.path.join(folder, new))
        count += 1

with open("names.json", "w", encoding="utf-8") as f:
    json.dump(names, f, ensure_ascii=False, indent=2)

print("Переименовано:", count)
