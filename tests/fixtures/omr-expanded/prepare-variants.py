"""Build the two frozen raster perturbations from the original digital scores."""

import argparse
from io import BytesIO
from pathlib import Path

import fitz
from PIL import Image, ImageChops, ImageFilter, ImageOps


def scan(image):
    return (ImageOps.grayscale(image)
            .rotate(1.2, resample=Image.Resampling.BICUBIC, fillcolor=255)
            .filter(ImageFilter.GaussianBlur(0.65)))


def photo(image):
    width, height = image.size
    # Use an inverse quadrilateral slightly larger than the page to retain edges.
    quad = (-0.055 * width, -0.04 * height, -0.01 * width, 1.06 * height,
            1.035 * width, 1.02 * height, 1.07 * width, -0.025 * height)
    warped = image.transform(image.size, Image.Transform.QUAD, quad,
                             resample=Image.Resampling.BICUBIC, fillcolor=(199, 196, 187))
    shade = Image.linear_gradient('L').rotate(38, fillcolor=0).resize(image.size)
    shade = shade.point(lambda value: 176 + round(value * 79 / 255)).convert('RGB')
    return ImageChops.multiply(warped, shade).filter(ImageFilter.GaussianBlur(0.8))


def write_variant(source, target, transform, dpi, quality):
    with fitz.open(source) as original, fitz.open() as result:
        for page in original:
            pixmap = page.get_pixmap(dpi=dpi, alpha=False)
            image = Image.frombytes('RGB', (pixmap.width, pixmap.height), pixmap.samples)
            encoded = BytesIO()
            transform(image).save(encoded, format='JPEG', quality=quality)
            output = result.new_page(width=page.rect.width, height=page.rect.height)
            output.insert_image(output.rect, stream=encoded.getbuffer().tobytes())
        result.save(target, no_new_id=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fixtures', type=Path)
    args = parser.parse_args()
    write_variant(args.fixtures / 'cavallini-caprice7-clarinet.pdf',
                  args.fixtures / 'cavallini-caprice7-clarinet-simulated-scan.pdf', scan, 150, 82)
    write_variant(args.fixtures / 'handel-hwv611-bass-clarinet.pdf',
                  args.fixtures / 'handel-hwv611-bass-clarinet-simulated-photo.pdf', photo, 160, 77)
