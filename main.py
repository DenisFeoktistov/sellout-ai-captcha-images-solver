import numpy as np
from PIL import Image
import matplotlib.pyplot as plt

import os
import shutil

DETAIL_COEFFICIENT = 4
REFERENCE_SIZE = (300, 300)
SIZE = DETAIL_COEFFICIENT * 360

DEBUG = False


def update_dir(name):
    new_dir_path = os.path.join(os.getcwd(), name)

    if os.path.exists(new_dir_path):
        shutil.rmtree(new_dir_path)
    os.makedirs(new_dir_path)


def is_complex_captcha(image):
    width, height = image.size

    scan_size = 2
    unique_limit = 4
    complex_coefficient_limit = 0.4

    cnt = 0
    total = 0
    for y in range(height):
        for x in range(width):
            if image.getpixel((x, y))[3] == 0:
                continue
            total += 1
            unique = set()

            for i in range(x - scan_size + 1, x + scan_size):
                for j in range(y - scan_size + 1, y + scan_size):
                    if 0 <= i < width and 0 <= j < height:
                        if np.abs(np.array(image.getpixel((i, j)), dtype=np.int64) - np.array(image.getpixel((x, y)),
                                                                                              dtype=np.int64)).sum() > 10:
                            unique.add(image.getpixel((i, j)))

            if len(unique) > unique_limit:
                cnt += 1

    is_complex = cnt > int(total * complex_coefficient_limit)

    if DEBUG:
        print(f"Captcha complex coefficient = {cnt / total}")

        if is_complex:
            print(f"It is more than complex coefficient limit {complex_coefficient_limit}, so captcha is complex")
            print("Captcha will be blured")
        else:
            print(f"It is less than complex coefficient limit {complex_coefficient_limit}, so captcha isn't complex")
            print(f"Captcha won't be blured")

    return cnt > int(total * complex_coefficient_limit)


def get_pixels_on_radius(image, center, radius):
    width, height = image.size
    pixels = np.array(image, dtype=int)

    angles = np.linspace(0, 2 * np.pi, int(360 * DETAIL_COEFFICIENT))
    coords = np.array(
        [
            (center[0] + radius * np.cos(angle), center[1] + radius * np.sin(angle))
            for angle in angles
        ],
        dtype=np.int64
    )

    coords[:, 0] = np.clip(coords[:, 0], 0, width - 1)
    coords[:, 1] = np.clip(coords[:, 1], 0, height - 1)

    return pixels[coords[:, 1], coords[:, 0]]


def print_two_pixel_array_lines(pixel_array1, pixel_array2, name):
    line_width = 30

    image_width = max(pixel_array1.shape[0], pixel_array2.shape[0])
    image_height = 2 * line_width
    image = Image.new('RGB', (image_width, image_height))

    for x in range(image_width):
        for y in range(line_width):
            if x < pixel_array1.shape[0]:
                image.putpixel((x, y), tuple(pixel_array1[x]))
            if x < pixel_array2.shape[0]:
                image.putpixel((x, line_width + y), tuple(pixel_array2[x]))

    image.save(f'{dir_name}/{name}.png')


def print_pixel_array_line(pixel_array1, name):
    line_width = 30

    image_width = pixel_array1.shape[0]
    image_height = 2 * line_width
    image = Image.new('RGBA', (image_width, image_height))

    for x in range(image_width):
        for y in range(line_width):
            image.putpixel((x, y), tuple(pixel_array1[x]))

    image.save(f'{dir_name}/{name}.png')


def are_similar(pixel1, pixel2):
    return (np.abs(pixel1 - pixel2) ** 2).sum() < 200


def blur_image(image, blur_size):
    width, height = image.size

    new_arr = np.zeros((height, width, 3), dtype=np.uint8)

    for y in range(height):
        for x in range(width):
            avg_color = [0, 0, 0]
            num_pixels = 0

            for i in range(x - blur_size + 1, x + blur_size):
                for j in range(y - blur_size + 1, y + blur_size):
                    if 0 <= i < width and 0 <= j < height:
                        num_pixels += 1
                        pixel_color = image.getpixel((i, j))

                        avg_color[0] += pixel_color[0]
                        avg_color[1] += pixel_color[1]
                        avg_color[2] += pixel_color[2]

            avg_color[0] //= num_pixels
            avg_color[1] //= num_pixels
            avg_color[2] //= num_pixels

            new_arr[y, x] = avg_color

    new_img = Image.fromarray(new_arr)

    if DEBUG:
        pass

    return new_img


def blur_array(arr, blur_size):
    new_arr = np.zeros_like(arr, dtype=np.uint8)

    for i in range(arr.shape[0]):
        cnt = 0

        tmp = [0, 0, 0]
        for j in range(i - blur_size + 1, i + blur_size):
            cnt += 1
            pixel_color = arr[j % arr.shape[0]]

            tmp[0] += pixel_color[0]
            tmp[1] += pixel_color[1]
            tmp[2] += pixel_color[2]

        new_arr[i][0] = tmp[0] // cnt
        new_arr[i][1] = tmp[1] // cnt
        new_arr[i][2] = tmp[2] // cnt

    return new_arr


def delete_unnecessary_pixels_2(pixel_array1, pixel_array2):
    s1 = delete_unnecessary_pixels(pixel_array1)
    s2 = delete_unnecessary_pixels(pixel_array2)

    return s1, s2


def delete_unnecessary_pixels(pixel_array):
    k = 7 * DETAIL_COEFFICIENT

    res = set()
    for i in range(k, pixel_array.shape[0] - k):
        array = pixel_array[i - k // 2:i + k // 2 + 1]

        cnt = 0
        for c in array:
            if are_similar(c, pixel_array[i]):
                cnt += 1

        if cnt < 5 * DETAIL_COEFFICIENT:
            res.add(i)

    return list(res)


def match_layouts(pixels_on_large_radius, pixels_on_small_radius, sector, step=1, print_step=10):
    res = list()
    start = int(-pixels_on_small_radius.shape[0] * (sector / 2))
    end = int(pixels_on_small_radius.shape[0] * (sector / 2))

    if sector == 1:
        start = 0
        end = pixels_on_small_radius.shape[0]

    pixels_on_small_radius = np.roll(pixels_on_small_radius, start, axis=0)

    for offset in range(start, end, step):
        s = 0

        for i in range(pixels_on_small_radius.shape[0]):
            if are_similar(pixels_on_large_radius[i], pixels_on_small_radius[i]):
                continue

            tmp = pixels_on_large_radius[i] - pixels_on_small_radius[i]
            tmp = tmp - tmp.min()

            s += (np.abs(tmp)).sum()

        s = np.abs(s)
        res.append((s, offset / DETAIL_COEFFICIENT))
        pixels_on_small_radius = np.roll(pixels_on_small_radius, step, axis=0)

        if DEBUG:
            if offset % print_step == 0:
                print_two_pixel_array_lines(pixels_on_small_radius, pixels_on_large_radius,
                                            f"Offset {offset / DETAIL_COEFFICIENT}")
    if DEBUG:
        res_data = np.array(res)
        x = res_data[:, 1]
        y = res_data[:, 0]

        plt.scatter(x, y)
        plt.show()

    return min(res)[1]


def make_a_slice_by_radius(image):
    center = image.size[0] // 2, image.size[1] // 2
    for radius_small in range(min(image.size[0], image.size[1]) // 2):
        print_pixel_array_line(get_pixels_on_radius(image, center, radius_small), f"slice_scan/radius_{radius_small}")


from PIL import Image


def make_png(image_input, image_output, centre=False):
    img = Image.open(image_input).convert('RGBA')

    # Get the color of the pixel at (1, 1)
    bg_color = img.getpixel((1, 1))
    bg_color2 = img.getpixel((150, 150))

    new_img = Image.new('RGBA', img.size)

    for x in range(img.width):
        for y in range(img.height):
            color = img.getpixel((x, y))

            if color == bg_color:
                new_img.putpixel((x, y), (255, 255, 255, 0))
            if color == bg_color2 and centre:
                new_img.putpixel((x, y), (255, 255, 255, 0))
            else:
                new_img.putpixel((x, y), color)

    new_img.save(image_output)


def overlay_images(image_large, image_small, x, result_name):
    new_image_large = image_large.split(".")[0] + ".png"
    new_image_small = image_small.split(".")[0] + ".png"
    make_png(image_large, new_image_large, centre=True)
    make_png(image_small, new_image_small)

    img1 = Image.open(new_image_large).convert('RGBA')
    img2 = Image.open(new_image_small).convert('RGBA')

    img2 = img2.rotate(-x)

    if img1.size != img2.size:
        img1 = img1.resize(img2.size)

    img2.paste(img1, (0, 0), img1)

    img2.save(result_name)


def match_layouts2(pixels_on_radius_1, pixels_on_radius_2, start, end, step=1, print_step=10):
    res = list()

    pixels_on_radius_2 = np.roll(pixels_on_radius_2, start, axis=0)

    for offset in range(start, end, step):
        s = 0

        for i in range(pixels_on_radius_2.shape[0]):
            if are_similar(pixels_on_radius_1[i], pixels_on_radius_2[i]):
                continue

            tmp = pixels_on_radius_1[i] - pixels_on_radius_2[i]
            tmp = tmp - tmp.min()

            s += (np.abs(tmp)).sum()

        s = np.abs(s)
        res.append((s, offset))
        pixels_on_radius_2 = np.roll(pixels_on_radius_2, step, axis=0)

        if DEBUG:
            if offset % print_step == 0:
                print_two_pixel_array_lines(pixels_on_radius_2, pixels_on_radius_1,
                                            f"Offset {offset / DETAIL_COEFFICIENT}")
    if DEBUG:
        res_data = np.array(res)
        x = res_data[:, 1]
        y = res_data[:, 0]

        plt.scatter(x, y)
        plt.show()

    return min(res)[1]


def solution(captcha_small_path, captcha_large_path):
    captcha_small = Image.open(captcha_small_path)
    captcha_large = Image.open(captcha_large_path)

    current_size = captcha_small.size

    if current_size != REFERENCE_SIZE:
        captcha_small = captcha_small.resize(REFERENCE_SIZE)

    current_size = captcha_large.size

    if current_size != REFERENCE_SIZE:
        captcha_large = captcha_large.resize(REFERENCE_SIZE)

    # blur = False
    # if is_complex_captcha(captcha_small):
    #     blur = True
    blur = True

    center_small = tuple(map(lambda x: x / 2, captcha_small.size))
    center_large = tuple(map(lambda x: x / 2, captcha_large.size))

    radius_small = captcha_small.size[0] // 3 - 6
    radius_large = captcha_large.size[0] // 3 + 6
    radius_large_2 = captcha_large.size[0] // 3 + 12

    pixels_on_small_radius = get_pixels_on_radius(captcha_small, center_small, radius_small)
    pixels_on_large_radius = get_pixels_on_radius(captcha_large, center_large, radius_large)
    pixels_on_large_radius_2 = get_pixels_on_radius(captcha_large, center_large, radius_large_2)

    if blur:
        blur1 = 12
        blur2 = 3

        pixels_on_small_radius = blur_array(pixels_on_small_radius, blur1)
        pixels_on_large_radius = blur_array(pixels_on_large_radius, blur1)
        pixels_on_large_radius_2 = blur_array(pixels_on_large_radius_2, blur1)

        pixels_on_small_radius = blur_array(pixels_on_small_radius, blur2)
        pixels_on_large_radius = blur_array(pixels_on_large_radius, blur2)
        pixels_on_large_radius_2 = blur_array(pixels_on_large_radius_2, blur2)

    res1 = match_layouts2(pixels_on_large_radius, pixels_on_small_radius, start=0, end=pixels_on_small_radius.shape[0],
                          step=10 * DETAIL_COEFFICIENT)
    res2 = match_layouts2(pixels_on_large_radius, pixels_on_small_radius, start=res1 - 15 * DETAIL_COEFFICIENT,
                          end=res1 + 15 * DETAIL_COEFFICIENT, step=1 * DETAIL_COEFFICIENT)

    offset = match_layouts2(pixels_on_large_radius, pixels_on_large_radius_2, start=-3 * DETAIL_COEFFICIENT, end=3 * DETAIL_COEFFICIENT, step=1, print_step=1)
    return (res2 + offset) // DETAIL_COEFFICIENT


if __name__ == "__main__":
    DEBUG = True

    if DEBUG:
        dir_name = "one_line_images"
        update_dir(dir_name)

        dir_name = "two_lines_images"
        update_dir(dir_name)

    # print(solution("imgSmal3.jpg", "imgBig3.jpg"))
    # res = solution("imgSmal5.jpg", "imgBig5.jpg")
    # print(res)
    # overlay_images("imgBig5.jpg", "imgSmal5.jpg", res, result_name="output.png")

    res = solution("captchas/imgSmal3.jpg", "captchas/imgBig3.jpg")
    print(res)
    overlay_images("captchas/imgBig3.jpg", "captchas/imgSmal3.jpg", res, result_name="output.png")

    # res = solution("imgSmal3.jpg", "imgBig3.jpg")
    # print(res)
    # overlay_images("imgBig3.jpg", "imgSmal3.jpg", res, result_name="output.png")
