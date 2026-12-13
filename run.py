import json
from pathlib import Path
from src.database import run_pipeline

def main():
    settings=json.loads(Path("config/settings.json").read_text(encoding="utf-8"))
    metrics=run_pipeline(settings)
    print("E-commerce relational joins completed.")
    for key,value in metrics.items():
        print(f"{key}: {value}")
    print(f"Outputs: {settings['output_dir']}")

if __name__=="__main__":
    main()
