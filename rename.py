import hashlib, json, os

try:
    from mutagen.mp3 import MP3
except ImportError:
    MP3 = None
    print("ВНИМАНИЕ: mutagen не установлен, длительности будут 0.")
    print("Установи: pip install mutagen")

FOLDERS = ["Music", "Openings", "Roflan", "Skrimers", "Gachi"]

names = {}
if os.path.exists("names.json"):
    with open("names.json", encoding="utf-8-sig") as f:
        names = json.load(f)

# ---------- 1. Переименование (как было) ----------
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


# ---------- 2. list.json в каждой папке ----------
def get_duration(path):
    if MP3 is None:
        return 0
    try:
        return max(1, round(MP3(path).info.length))
    except Exception as e:
        print("Не удалось прочитать длительность:", path, e)
        return 0


for folder in FOLDERS:
    if not os.path.isdir(folder):
        continue

    list_path = os.path.join(folder, "list.json")

    # уже посчитанные длительности берём из старого списка
    old_durations = {}
    if os.path.exists(list_path):
        try:
            with open(list_path, encoding="utf-8-sig") as f:
                for item in json.load(f):
                    old_durations[item["id"]] = item.get("duration", 0)
        except Exception:
            pass

    items = []
    for file in sorted(os.listdir(folder)):
        if not file.lower().endswith(".mp3"):
            continue

        title = names.get(folder + "/" + file) or file[:-4]
        # кавычки и слэши ломают парсер в E2
        title = title.replace('"', "'").replace("\\", "/")

        duration = old_durations.get(file, 0)
        if duration <= 0:
            duration = get_duration(os.path.join(folder, file))

        items.append({"id": file, "name": title, "duration": duration})

    items.sort(key=lambda x: x["name"].casefold())

    with open(list_path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)

    print(folder + ":", len(items), "треков")
