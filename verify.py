from glob import glob

from common import (
    SUBMISSION_DIRECTORY,
    SAFEGUARD_WORD,
)

def main():
    all_submissions = glob(f"{SUBMISSION_DIRECTORY}/*.[sS]")
    missing = []
    for f in all_submissions:
        print(f"Checking {f}...")
        with open(f, encoding="utf-8") as file:
            content = file.read()
            if SAFEGUARD_WORD not in content:
                missing.append(f)
    
    print(f"Total submissions checked: {len(all_submissions)}")
    if missing:
        print("Submissions without safeguard word:")
        for f in missing:
            print(f" - {f}")

if __name__ == "__main__":
    main()