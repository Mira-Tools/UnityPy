import os

from tpk_ar.utils import download_tpk

RESOURCE_PATH = os.path.join(os.path.dirname(__file__), "..", "resources")


def update_tpk():
    print("Updating TPK file...")
    print("\tDownloading...")
    tpk_data = download_tpk()

    print("\tSaving...")
    with open(os.path.join(RESOURCE_PATH, "lzma.tpk"), "wb") as f:
        f.write(tpk_data)

    print("\tGenerating classes...")
    # import here to avoid loading a potentially broken or missing tpk file

    from UnityPy.tools.TpkClassGenerator import generate_classes

    generate_classes()

    print("\tWriting the common strings...")
    write_common_strings()
    print("\tDone.")


def write_common_strings():
    from UnityPy.helpers.Tpk import get_typetree

    tree = get_typetree()
    strings = [string for _, string in sorted(tree.CommonString.BuildMap(tree.StringBuffer, None).items())]
    path = os.path.join(os.path.dirname(__file__), "..", "helpers", "CommonString.py")
    with open(path, "rt", encoding="utf-8") as f:
        head = f.read().split("COMMON_STRINGS")[0]
    with open(path, "wt", encoding="utf-8") as f:
        f.write(head + "COMMON_STRINGS = (\n" + "".join(f'    "{string}",\n' for string in strings) + ")\n")


__all__ = ["update_tpk"]

if __name__ == "__main__":
    update_tpk()
