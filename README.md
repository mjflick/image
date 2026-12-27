# image

Resize, crop, rotate, convert and draw on JPEG, PNG and WebP pictures in
[Strada](https://github.com/strada-lang/strada-lang), with limits that make
it usable for uploads.

```bash
pacco add image
sudo apt install libgd-dev        # Debian, Ubuntu; Fedora: gd-devel; macOS: brew install gd
```

```strada
use lib "pacco_modules";
use Image;

func main() int {
    my $img = Image->load("photo.jpg");                 # turned upright (EXIF)
    $img->thumbnail(200, 200)->save("thumb.webp");      # cut to a square
    $img->resize(width => 1200)->save("web.jpg", quality => 80);

    # an upload: bytes, with limits
    my $safe = Image->from_data(core::slurp("photo.jpg"), max_pixels => 20000000, formats => ["jpeg", "png"]);
    core::spew("part.png", $safe->crop(10, 10, 300, 200)->rotate(90)->to_data("png"));

    my $card = Image->new(400, 200, "#ffffff");
    $card->fill_rect(0, 0, 400, 40, "#204080");
    $card->overlay($img->resize(width => 100), 20, 60, opacity => 0.8);
    $card->text(20, 28, "Hello", font => "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                size => 16, color => "white");
    $card->save("card.png");
    return 0;
}
```

The comment at the top of `lib/Image.strada` is the reference
(`stradadoc lib/Image.strada`).

## Why GD

libgd is one small package on every system and knows only a few formats; the
decoders are libjpeg, libpng and libwebp. ImageMagick would bring a hundred
more formats, and their holes, into a program that opens strangers' files;
libvips is faster on very large pictures but a much bigger installation. GD
only reads, writes and draws text here: scaling (Lanczos, aware of
transparency), rotating, mixing and shapes are this module's own C code.

A program built where GD is missing still compiles. `Image::info` works in it,
everything else throws; `Image::available()` tells.

## Limits

- Before anything is decoded the size in the header is checked (default: 40
  million pixels, 64 MB), as are the format and the number of JPEG scans.
  What passes is still decoded by C libraries: keep them up to date.
- No animation, no colour management (ICC profiles are dropped), 8 bits per
  channel, 7 bits of transparency.
- Written files hold pixels only: EXIF and GPS data are gone.
- A 12 megapixel JPEG takes about 0.2 s to read and as long to scale down.

## Tested against

Pillow: reading (also CMYK, progressive, palette and transparent files), all
eight EXIF orientations, scaling and overlaying agree with it to 2 of 255. Cut
and randomly damaged files, valgrind. libgd 2.3.3 on Linux x86-64; not tried
on macOS. AVIF and HEIC, which some builds of GD know, are not offered.

## Licence

GPL-2.0. libgd has its own BSD-like licence.
