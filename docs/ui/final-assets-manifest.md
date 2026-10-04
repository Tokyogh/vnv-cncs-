# VINOVA final asset handoff

Add approved F15 files under `static/img/ui/final/`. The optional template tag
checks each allow-listed path first, so an absent file leaves the current
designed fallback in place and does not create a broken-image request. The
public and login layouts already contain the image slots, masks, and responsive
crops; adding a file activates its slot without changing page structure.

| Slot | Expected file / source | Source dimensions | Slot behavior |
| --- | --- | --- | --- |
| Brand | `vinova-symbol.svg` | Vector, transparent, square brand symbol | Contained in the existing 40×40 mark; the VINOVA name remains beside it |
| Home hero | `home-hero.webp` | 1920×1200 or larger, 8:5 | Cover; focal point 68% 60%; eager and high priority |
| Vehicles | VINOVA media library, one approved image per vehicle | 1600×1200 or larger, 4:3 preferred | Existing vehicle media model; cards cover at center; detail stage uses its existing gallery and controls |
| Showroom | `showroom.webp` | 1600×1200 or larger, 4:3 | Cover; focal point 62% center |
| Workshop | `workshop.webp` | 1920×840 or larger, 16:7 | Cover; focal point 72% center; existing navy overlay stays above the photo |
| Contact branch | `contact-branch.webp` | 1200×1600 or larger, 3:4 | Cover; focal point 66% center; narrows to the existing full-width mobile slot |
| Login | `login-night.webp` | 1440×1800 or larger, 4:5 | Cover; focal point 72% center; existing contrast overlay stays above the photo |

Use WebP for photographs and SVG for the logo. Do not bake copy or UI into the
images. Dynamic vehicle media continues to come from the existing media records;
do not replace each vehicle's photo with a shared static image. All photo tags
use async decoding; non-hero images are lazy, while the home hero is eager with
`fetchpriority="high"`. Empty slots retain their gradient/icon fallback.

After delivery, copy the named public assets into this directory and add each
vehicle image to its corresponding existing media record. Then run the F15
image validation and final F16 screenshot matrix for crop, contrast, responsive
behavior, and light/dark composition.
