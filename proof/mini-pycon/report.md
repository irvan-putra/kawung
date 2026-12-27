# Design check

Palette: palette/mini-pycon-jakarta.json. Sizes: 16, 32, 48, 120. References: psf-python-two-snakes.svg.


## 01-mask-rising-body - WARN

- **PASS** `palette` every colour is a project token
- **PASS** `layers` named layers: ['mark']
- **PASS** `stroke-weight` thinnest stroke is 17.1 at 512 (floor 15)
- **PASS** `contrast` every colour clears one surface
- **PASS** `one-shape` one continuous shape
- **INFO** `loop` 0 enclosed hole(s) in the silhouette
- **WARN** `size-16` thinnest stroke 0.53 px; 2 filled detail(s) under 1.5 px; 3 separated region(s), largest colour 47% of the mark; 58% of the mark lands on a palette colour, 42% is blend; edge contrast 50 of 255 | a 0.53 px stroke cannot be drawn at 16 px: it arrives as a faint haze; 2 filled detail(s) below 1.5 px: [('mark', 1.23), ('mark', 1.23)]
- **MEASURED** `size-32` thinnest stroke 1.07 px; 11 separated region(s), largest colour 63% of the mark; 66% of the mark lands on a palette colour, 34% is blend; edge contrast 49 of 255
- **MEASURED** `size-48` thinnest stroke 1.60 px; 11 separated region(s), largest colour 58% of the mark; 84% of the mark lands on a palette colour, 17% is blend; edge contrast 55 of 255
- **MEASURED** `size-120` thinnest stroke 4.00 px; 11 separated region(s), largest colour 56% of the mark; 94% of the mark lands on a palette colour, 6% is blend; edge contrast 55 of 255
- **INFO** `square-silhouette` silhouette fills 51% of its bounding square - not square
- **PASS** `similarity` clear of every reference

## 02-monas-crowned-by-mask - WARN

- **PASS** `palette` every colour is a project token
- **PASS** `layers` named layers: ['mark']
- **WARN** `stroke-weight` thinnest stroke is 14.5 at 512 (floor 15)
- **PASS** `contrast` every colour clears one surface
- **PASS** `one-shape` one continuous shape
- **INFO** `loop` 0 enclosed hole(s) in the silhouette
- **WARN** `size-16` thinnest stroke 0.45 px; 3 filled detail(s) under 1.5 px; 6 separated region(s), largest colour 38% of the mark; 38% of the mark lands on a palette colour, 62% is blend; edge contrast 48 of 255 | a 0.45 px stroke cannot be drawn at 16 px: it arrives as a faint haze; 3 filled detail(s) below 1.5 px: [('mark', 0.64), ('mark', 1.01), ('mark', 1.01)]
- **WARN** `size-32` thinnest stroke 0.91 px; 1 filled detail(s) under 1.5 px; 11 separated region(s), largest colour 37% of the mark; 66% of the mark lands on a palette colour, 34% is blend; edge contrast 67 of 255 | a 0.91 px stroke cannot be drawn at 32 px: it arrives as a faint haze; 1 filled detail(s) below 1.5 px: [('mark', 1.28)]
- **MEASURED** `size-48` thinnest stroke 1.36 px; 10 separated region(s), largest colour 33% of the mark; 80% of the mark lands on a palette colour, 20% is blend; edge contrast 63 of 255
- **MEASURED** `size-120` thinnest stroke 3.40 px; 9 separated region(s), largest colour 37% of the mark; 93% of the mark lands on a palette colour, 7% is blend; edge contrast 58 of 255
- **INFO** `square-silhouette` silhouette fills 48% of its bounding square - not square
- **PASS** `similarity` clear of every reference

## 03-one-batik-tile - WARN

- **PASS** `palette` every colour is a project token
- **PASS** `layers` named layers: ['mark']
- **WARN** `stroke-weight` thinnest stroke is 13.7 at 512 (floor 15)
- **PASS** `contrast` every colour clears one surface
- **PASS** `one-shape` one continuous shape
- **INFO** `loop` 4 enclosed hole(s) in the silhouette
- **WARN** `size-16` thinnest stroke 0.43 px; 3 filled detail(s) under 1.5 px; 3 separated region(s), largest colour 88% of the mark; 71% of the mark lands on a palette colour, 29% is blend; edge contrast 55 of 255 | a 0.43 px stroke cannot be drawn at 16 px: it arrives as a faint haze; 3 filled detail(s) below 1.5 px: [('mark', 0.64), ('mark', 0.96), ('mark', 0.96)]
- **WARN** `size-32` thinnest stroke 0.85 px; 1 filled detail(s) under 1.5 px; 4 separated region(s), largest colour 75% of the mark; 76% of the mark lands on a palette colour, 24% is blend; edge contrast 53 of 255 | a 0.85 px stroke cannot be drawn at 32 px: it arrives as a faint haze; 1 filled detail(s) below 1.5 px: [('mark', 1.28)]
- **MEASURED** `size-48` thinnest stroke 1.28 px; 6 separated region(s), largest colour 77% of the mark; 82% of the mark lands on a palette colour, 18% is blend; edge contrast 63 of 255
- **MEASURED** `size-120` thinnest stroke 3.20 px; 8 separated region(s), largest colour 76% of the mark; 92% of the mark lands on a palette colour, 8% is blend; edge contrast 66 of 255
- **INFO** `square-silhouette` silhouette fills 52% of its bounding square - not square
- **WARN** `similarity` silhouette 0.69 of psf-python-two-snakes.svg is close to the 0.85 copy line, though the shape differs (Hu 11.246)

## 04-lockup-line - WARN

- **PASS** `palette` every colour is a project token
- **PASS** `layers` named layers: ['mark']
- **PASS** `stroke-weight` thinnest stroke is 15.4 at 512 (floor 15)
- **PASS** `contrast` every colour clears one surface
- **WARN** `one-shape` 3 separate parts: [13593, 557, 459]
- **INFO** `loop` 0 enclosed hole(s) in the silhouette
- **WARN** `size-16` thinnest stroke 0.48 px; 2 filled detail(s) under 1.5 px; 4 separated region(s), largest colour 36% of the mark; 55% of the mark lands on a palette colour, 45% is blend; edge contrast 59 of 255 | a 0.48 px stroke cannot be drawn at 16 px: it arrives as a faint haze; 2 filled detail(s) below 1.5 px: [('mark', 1.12), ('mark', 1.12)]
- **WARN** `size-32` thinnest stroke 0.96 px; 11 separated region(s), largest colour 31% of the mark; 81% of the mark lands on a palette colour, 19% is blend; edge contrast 60 of 255 | a 0.96 px stroke cannot be drawn at 32 px: it arrives as a faint haze
- **MEASURED** `size-48` thinnest stroke 1.44 px; 12 separated region(s), largest colour 35% of the mark; 84% of the mark lands on a palette colour, 16% is blend; edge contrast 54 of 255
- **MEASURED** `size-120` thinnest stroke 3.60 px; 10 separated region(s), largest colour 35% of the mark; 95% of the mark lands on a palette colour, 5% is blend; edge contrast 53 of 255
- **INFO** `square-silhouette` silhouette fills 47% of its bounding square - not square
- **PASS** `similarity` clear of every reference

## 05-solid-silhouette - WARN

- **PASS** `palette` every colour is a project token
- **PASS** `layers` named layers: ['mark']
- **PASS** `stroke-weight` thinnest stroke is 17.1 at 512 (floor 15)
- **PASS** `contrast` every colour clears one surface
- **PASS** `one-shape` one continuous shape
- **INFO** `loop` 0 enclosed hole(s) in the silhouette
- **WARN** `size-16` thinnest stroke 0.53 px; 2 filled detail(s) under 1.5 px; 3 separated region(s), largest colour 75% of the mark; 47% of the mark lands on a palette colour, 53% is blend; edge contrast 79 of 255 | a 0.53 px stroke cannot be drawn at 16 px: it arrives as a faint haze; 2 filled detail(s) below 1.5 px: [('mark', 1.33), ('mark', 1.33)]
- **MEASURED** `size-32` thinnest stroke 1.07 px; 2 separated region(s), largest colour 87% of the mark; 71% of the mark lands on a palette colour, 29% is blend; edge contrast 96 of 255
- **MEASURED** `size-48` thinnest stroke 1.60 px; 2 separated region(s), largest colour 93% of the mark; 84% of the mark lands on a palette colour, 16% is blend; edge contrast 79 of 255
- **MEASURED** `size-120` thinnest stroke 4.00 px; 2 separated region(s), largest colour 95% of the mark; 93% of the mark lands on a palette colour, 7% is blend; edge contrast 81 of 255
- **INFO** `square-silhouette` silhouette fills 54% of its bounding square - not square
- **PASS** `similarity` clear of every reference
