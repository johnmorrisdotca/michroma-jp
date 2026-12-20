"""Check the desktop and web fonts against the package version."""
from fontTools.ttLib import TTFont

from build_font import FONT_REVISION, POSTSCRIPT, ROOT, package_version


TTF = ROOT / "fonts" / f"{POSTSCRIPT}.ttf"


def outline(font, name):
    return font["glyf"][name].getCoordinates(font["glyf"])


def main():
    font = TTFont(TTF, checkChecksums=2)
    web = TTFont(TTF.with_suffix(".woff2"), checkChecksums=2)
    version = package_version()
    for face in (font, web):
        assert abs(face["head"].fontRevision - FONT_REVISION) < 1 / 65536
        for index, label in ((3, f"{version};{POSTSCRIPT}"), (5, f"Version {version}")):
            names = {n.toUnicode() for n in face["name"].names if n.nameID == index}
            assert names == {label}, (index, names)
    assert font.getBestCmap() == web.getBestCmap()
    assert font["hmtx"].metrics == web["hmtx"].metrics
    for name in font.getGlyphOrder():
        assert outline(font, name) == outline(web, name), name
    print("TTF and WOFF2 match.")


if __name__ == "__main__":
    main()
