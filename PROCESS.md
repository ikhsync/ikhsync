# How I made Dark Matter

I started with a single flash. I wanted someone to see it twice, then go back to the top and notice that the terminal had recorded both arrivals all along.

<picture>
  <img src="./transmission.svg#static" width="100%" alt="The terminal shows two copies of one pulse, each with a sharp peak and a smaller shoulder.">
</picture>

## One source, two paths

I drew two curves around the black hole and gave them different travel times. The upper path arrives at **3.43 s**, the lower one at **4.90 s**. The small shoulder on each pulse is the clue that they belong together.

<picture>
  <img src="./transmission.svg?view=echo-static#echo-static" width="100%" alt="Two paths connect a star and an observer. The two matching pulses below show the 1.47-second delay.">
</picture>

[Try aligning the traces](https://ikhsync.github.io/ikhsync/)

Astronomers use variations in the brightness of gravitationally lensed objects to measure time delays. The light follows different routes through a gravitational field. I chose the delay here to make it easy to see. The curves are an illustration, and the seconds are animation time.

I called this scene *Light echo*. Its physical inspiration is a [gravitational lensing time delay](https://www.epfl.ch/labs/lastro/scientific-activities/cosmograil/). An [astronomical light echo](https://science.nasa.gov/asset/hubble/v838-monocerotis/) usually involves light scattered by dust.

## A message across 52 weeks

I laid out 364 squares in seven rows. Each square gets a brightness and a starting phase from the same sequence of sample values, seeded with `1207`. The middle 28 columns bend inward. The farther a square gets into its cycle, the faster it falls.

<picture>
  <img src="./gravity.svg#static" width="100%" alt="The sample calendar frozen two seconds into its orbit. The middle row carries a separate Morse signal.">
</picture>

The small lights across the middle sit on a separate layer. I used one week of space for a dot, three for a dash, one for a gap inside a letter and three between letters.

<picture>
  <img src="./signal.svg#static" width="100%" alt="The four groups of Morse marks spell SYNC. The gap between Y and N crosses the center of the black hole.">
</picture>

The four letters take up **43 columns**, including the pauses. Four quiet columns on the left and five on the right put the gap between Y and N over the center of the lens.

## Inside the files

- [transmission.svg](./transmission.svg) contains both the greeting and the light paths. The `#echo` view selects the second scene. Both arrivals share a seven-second clock inside that scene.
- [gravity.svg](./gravity.svg) and the decoding strip in [signal.svg](./signal.svg) use the same 52-column map. Run `python tools/orbit.py` with Python 3.10 or later to rebuild both from the [drawing rules](./tools/orbit.py).
- [dark-matter.gif](./dark-matter.gif) is the original 60-frame render. I kept its violet gas texture in the [smaller composition](./assets/mobile.gif) and in both stills. The [framing script](./tools/cover.py) starts with that GIF. The original gas renderer is not part of this repository.
- The alignment experiment runs separately on GitHub Pages. Its [source code](./docs/index.html) uses one synthetic pulse and the same delay as the diagram.

The profile uses images, links and two native disclosures. Each image can start at a different time. The matching shapes connect the scenes even when they play out of step. With reduced motion enabled, the story is visible in still frames.

[Back to the profile](https://github.com/ikhsync)
