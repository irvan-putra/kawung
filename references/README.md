# Reference set for the similarity check

`psf-python-two-snakes.svg` - the Python logo device, downloaded 27 December 2026 from
<https://s3.dualstack.us-east-2.amazonaws.com/pythondotorg-assets/media/files/python-logo-only.svg>,
linked from <https://www.python.org/community/logos/> as "SVG format of only two snakes".

It is here for measurement only: `design.py similar` renders it to a silhouette and compares
numbers. It is never shown, never composed into a mark, and never shipped with a project. The
Python logo is a trademark of the Python Software Foundation; the point of the check is to stay
clear of it, not to use it.

The limits in `design.py` were set by measuring this file against itself and against controls:
an exact copy scores 1.000 silhouette overlap, a recoloured copy 1.000, a plain circle 0.778, a
rounded square 0.654, a 45-degree diamond outline 0.562. The 0.85 copy line sits above every
control and below a copy; the 0.60 + Hu 4.0 line catches a redrawn version of the same shape.
