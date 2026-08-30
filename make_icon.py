"""
Erzeugt das Ru-Online-Logo: icon.png (512x512) und icon.ico (mehrere Größen).

Designsystem (../Ru-Design/DESIGN.md): weißer Punkt auf dem einzigen Akzent
#2A4CE0, dazu ein grüner Präsenzpunkt (Status "aktiv") — wie eine Wortmarke,
zur App-Kachel gemacht.

    pip install pillow
    python make_icon.py

Das Ergebnis ist eingecheckt; dieses Skript nur bei Designänderungen ausführen.
"""

from PIL import Image, ImageDraw

SIZE = 512
SS = 4                      # Supersampling für weiche Kanten
S = SIZE * SS

BLUE = (42, 76, 224, 255)   # #2A4CE0
WHITE = (255, 255, 255, 255)
GREEN = (18, 150, 90, 255)  # #12965A


def build() -> Image.Image:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Abgerundetes Quadrat in Akzentblau
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.235), fill=BLUE)

    # Zentraler weißer Punkt (die Wortmarke)
    cx, cy, r = S * 0.44, S * 0.44, S * 0.205
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE)

    # Grüner Präsenzpunkt unten rechts, mit weißem Ring abgesetzt
    px, py, pr = S * 0.72, S * 0.72, S * 0.16
    halo = int(S * 0.035)
    d.ellipse([px - pr - halo, py - pr - halo, px + pr + halo, py + pr + halo],
              fill=BLUE)
    d.ellipse([px - pr - halo, py - pr - halo, px + pr + halo, py + pr + halo],
              outline=WHITE, width=halo)
    d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=GREEN)

    return img.resize((SIZE, SIZE), Image.LANCZOS)


def main() -> None:
    icon = build()
    icon.save("icon.png")
    icon.save("icon.ico",
              sizes=[(16, 16), (32, 32), (48, 48), (64, 64),
                     (128, 128), (256, 256)])
    print("icon.png und icon.ico geschrieben.")


if __name__ == "__main__":
    main()
