"""Generate the sample calendar and its Morse key. Python 3.10+, standard library."""

from math import cos, degrees, sin
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
STEP, ROW, RATE = 14.28, 14.0625, 0.093
SEED = 1207
MESSAGE = (("S", "..."), ("Y", "-.--"), ("N", "-."), ("C", "-.-."))


def sample():
    """Read two values per day, in weekday-major order, just as in the canvas study."""
    state = SEED
    while True:
        state = state * 16807 % 2147483647
        yield state / 2147483647


def encode():
    """Store marks as (start, length) in columns, numbered from one."""
    groups, col = [], 5
    for letter, code in MESSAGE:
        marks = []
        for symbol in code:
            length = 3 if symbol == "-" else 1
            marks.append((col, length))
            col += length + 1
        groups.append((letter, marks))
        col += 2  # the last one-unit gap becomes a three-unit letter space
    assert col - 3 == 48
    return groups


def x_at(col):
    return (col - 26.5) * STEP


def glyphs(marks, diameter):
    elements = []
    for start, length in marks:
        x = x_at(start) - diameter / 2
        width = (length - 1) * STEP + diameter
        elements.append(
            f'<rect data-week="{start}" data-units="{length}" x="{x:.3f}" '
            f'y="{-diameter/2:g}" width="{width:.3f}" height="{diameter:g}" rx="{diameter/2:g}"/>'
        )
    return "\n        ".join(elements)


def squares():
    rng = sample()
    values = [[(next(rng), next(rng)) for _ in range(52)] for _ in range(7)]
    columns = []
    for col in range(1, 53):
        x = x_at(col)
        strength = max(0, 1 - abs(col - 26.5) / 14)
        attr = f' class="near" style="--x:{x:.4f}px;--pull:{strength:.7f}"' if strength else ""
        columns.append(f"      <g{attr}>")
        for row in range(7):
            y = (row - 3) * ROW
            q, phase = values[row][col - 1]
            brightness = .26 + .74 * q ** 3 if q > .58 else .075
            # Freeze the two-second pose for readers who prefer less motion.
            f = (2 * RATE + phase) % 1
            pull = f ** 3 * strength
            spin = 2.8 * pull
            dx = (x * cos(spin) - y * sin(spin)) * (1 - pull)
            dy = (y * cos(spin) + x * sin(spin)) * (1 - pull)
            transform = f"translate({dx:.2f} {dy:.2f})"
            props = ""
            if strength:
                transform += f" rotate({degrees(5.8*pull):.2f}) scale({1-pull:.5f})"
                fade = min(1, f * 13, (1 - f) * 13)
                props = f' class="r{row}" opacity="{fade:.4f}" style="--phase:{-phase/RATE:.4f}s"'
            columns.append(f'        <use href="#tile"{props} fill-opacity="{brightness:.3f}" '
                           f'transform="{transform}"/>')
        columns.append("      </g>")
    return "\n".join(columns)


# Declare both aspect ratios as views. Targeting the root for the wide still
# can leave Chromium using the narrow height when a <picture> source changes.
CALENDAR = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 142" width="840">
  <title>Contribution orbit. A sample of 52 weeks, with a message in the middle.</title>
  <view id="static" viewBox="0 0 840 142"/>
  <view id="narrow" viewBox="0 -25 840 192"/>
  <view id="narrow-still" viewBox="0 -25 840 192"/>
  <defs>
    <radialGradient id="shadow">
      <stop offset=".18" stop-color="#030308"/>
      <stop offset=".25" stop-color="#bc92fc" stop-opacity=".48"/>
      <stop offset=".43" stop-color="#06030e" stop-opacity=".9"/>
      <stop offset="1" stop-color="#080610" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="quiet" x2="0" y2="1">
      <stop stop-color="#080610" stop-opacity="0"/>
      <stop offset=".33" stop-color="#080610" stop-opacity=".67"/>
      <stop offset=".67" stop-color="#080610" stop-opacity=".67"/>
      <stop offset="1" stop-color="#080610" stop-opacity="0"/>
    </linearGradient>
    <rect id="tile" x="-5.284" y="-5.284" width="10.568" height="10.568"/>
    <clipPath id="bounds"><rect x="-371.28" y="-57" width="742.56" height="114"/></clipPath>
  </defs>
  <style>
    :is(#narrow,#narrow-still):target ~ #calendar > rect{y:-25px;height:192px}
    :is(#narrow,#narrow-still):target ~ defs #bounds rect{y:-83px;height:166px}
    :is(#narrow,#narrow-still):target ~ defs #tile{y:-3.603px;height:7.206px}
    :is(#narrow,#narrow-still):target ~ #calendar #field{transform:scaleY(1.46667)}
    :is(#narrow,#narrow-still):target ~ #calendar #lens{transform:scale(1.15)}
    :is(#narrow,#narrow-still):target ~ #calendar #marks rect{stroke:#e1c7ff;stroke-width:1.8}
    :is(#narrow,#narrow-still):target ~ #calendar #marks{opacity:.95}
    .r0{--y:-42.1875px}.r1{--y:-28.125px}.r2{--y:-14.0625px}.r3{--y:0px}
    .r4{--y:14.0625px}.r5{--y:28.125px}.r6{--y:42.1875px}
    @keyframes drift{
      from{transform:rotate(0rad) scale(1) translate(var(--x),var(--y)) rotate(0rad)}
      to{transform:rotate(calc(var(--pull)*2.8rad)) scale(calc(1 - var(--pull))) translate(var(--x),var(--y)) rotate(calc(var(--pull)*3rad))}
    }
    @keyframes fade{0%,100%{opacity:0}7.692%,92.308%{opacity:1}}
    @media (prefers-reduced-motion:no-preference){
      .near use{animation:fade 10.75269s linear var(--phase) infinite,
                            drift 10.75269s cubic-bezier(.333333,0,.666667,0) var(--phase) infinite}
    }
    :is(#static,#narrow-still):target ~ #calendar .near use{animation:none}
  </style>
  <g id="calendar">
    <rect width="840" height="142" rx="7" fill="#080610"/>
    <g transform="translate(420 71)" clip-path="url(#bounds)">
      <!-- Seed 1207. Outer columns stay still; columns 13 through 40 fall inward. -->
      <g id="field" fill="#dcbeff">
@SQUARES@
      </g>
      <rect x="-371.28" y="-11" width="742.56" height="22" fill="url(#quiet)"/>
      <g id="lens">
        <circle r="64" fill="url(#shadow)"/>
        <circle r="14.7" fill="#030308" stroke="#d3abff" stroke-width="1.35"/>
        <path d="M39.1-2.24A41.625 6.525 0 1 1-39.77-1.93" transform="rotate(-24)"
              fill="none" stroke="#dcbeff" stroke-width="1.6"/>
      </g>
      <!-- Separate from the sample intensities. One week per Morse unit. -->
      <g id="marks" fill="#e1c7ff" opacity=".85">
        @MARKS@
      </g>
    </g>
  </g>
</svg>
"""


SIGNAL = """<svg xmlns="http://www.w3.org/2000/svg" id="static" width="840" viewBox="0 0 840 170">
  <title>One last signal. SYNC in Morse code, over 52 weeks.</title>
  <view id="footer" viewBox="0 200 840 110"/>
  <view id="footer-mobile" viewBox="0 330 840 232"/>
  <style>
    text{font:54px Consolas,"Liberation Mono",monospace;fill:#f4edff;text-anchor:middle}
    #end,#mobile,view:target ~ #message{display:none}
    #footer:target ~ #end,#footer-mobile:target ~ #mobile{display:inline}
    .caption{font-size:14px;letter-spacing:2.15px;fill:#e0c7ff}
    #mobile .caption{font-size:31px;letter-spacing:2px}
    @media (max-width:720px){#signature{transform:scale(1.2)}}
    @media (max-width:590px){#signature{transform:scale(1.45)}}
    @media (max-width:480px){#signature{transform:scale(1.72)}}
    @media (max-width:320px){#compact{transform:scale(1.14)}}
    @keyframes read{from{opacity:.68}70%{opacity:1;fill:#fff}to{opacity:1}}
    @media (prefers-reduced-motion:no-preference){
      .letter{animation:read .85s ease-out var(--delay) both}
    }
    #static:target .letter{animation:none}
  </style>
  <defs>
    <linearGradient id="limb" x2="0" y2="1">
      <stop stop-color="#dcbeff"/><stop offset=".018" stop-color="#8835d3"/>
      <stop offset=".09" stop-color="#201531"/><stop offset=".19" stop-color="#080610"/>
    </linearGradient>
    <filter id="glow" x="-20%" y="-60%" width="140%" height="220%" color-interpolation-filters="sRGB">
      <feGaussianBlur stdDeviation="17"/>
    </filter>
    <path id="spark" d="M0-7Q.65-.7 7 0Q.65.7 0 7Q-.65.7-7 0Q-.65-.7 0-7Z" fill="#f2e6ff" stroke="#dec6ff" stroke-width=".75"/>
    <clipPath id="wide"><rect width="840" height="110" rx="7"/></clipPath>
    <clipPath id="small"><rect width="840" height="232" rx="7"/></clipPath>
  </defs>
  <g id="message">
    <rect width="840" height="170" rx="7" fill="#100a1c"/>
    <g transform="translate(420 45)">
      <path d="M-371.28-19H371.28" stroke="#805da1" stroke-width="6" stroke-dasharray="2 12.28" stroke-dashoffset="-6.14"/>
      <g fill="#d6acff">
@LETTERS@
      </g>
    </g>
  </g>
  <g id="end" transform="translate(0 200)" clip-path="url(#wide)">
    <rect width="840" height="110" fill="#080610"/>
    <ellipse cx="420" cy="188" rx="588" ry="108" fill="#9b43e6" opacity=".52" filter="url(#glow)"/>
    <ellipse cx="420" cy="195" rx="588" ry="108" fill="url(#limb)"/>
    <g transform="translate(420 46)">
      <g id="signature">
        <use href="#spark" x="-128"/><use href="#spark" x="128" opacity=".58"/>
        <text class="caption" y="4">END OF TRANSMISSION</text>
      </g>
    </g>
  </g>
  <g id="mobile" transform="translate(0 330)" clip-path="url(#small)">
    <rect width="840" height="232" fill="#080610"/>
    <ellipse cx="420" cy="433" rx="588" ry="281" fill="#9b43e6" opacity=".52" filter="url(#glow)"/>
    <ellipse cx="420" cy="451" rx="588" ry="281" fill="url(#limb)"/>
    <g transform="translate(420 92)">
      <g id="compact">
        <g transform="scale(2.12)"><use href="#spark" x="-113"/><use href="#spark" x="113" opacity=".58"/></g>
        <text class="caption" y="10">END OF TRANSMISSION</text>
      </g>
    </g>
  </g>
</svg>
"""


def render():
    groups = encode()
    marks = glyphs([mark for _, group in groups for mark in group], 6.8)
    letters = []
    for n, (letter, group) in enumerate(groups):
        center = (x_at(group[0][0]) + x_at(sum(group[-1]) - 1)) / 2
        letters.append(f'        <g class="letter" style="--delay:{.48*n:g}s">\n'
                       f'        {glyphs(group, 11)}\n'
                       f'          <path d="M{center:.2f} 15v16" stroke="#855fa7" stroke-width="2"/>\n'
                       f'          <text x="{center:.2f}" y="91">{letter}</text>\n'
                       '        </g>')
    return {
        "gravity.svg": CALENDAR.replace("@SQUARES@", squares()).replace("@MARKS@", marks),
        "signal.svg": SIGNAL.replace("@LETTERS@", "\n".join(letters)),
    }


if __name__ == "__main__":
    for name, svg in render().items():
        ET.fromstring(svg)
        (ROOT / name).write_text(svg, encoding="utf-8", newline="\n")
