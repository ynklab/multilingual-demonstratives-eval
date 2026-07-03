from pathlib import Path

base_path = Path("./outputs/dataset")
extension = ".png"

pictures = list(str(path) for path in base_path.glob(f"*{extension}"))
