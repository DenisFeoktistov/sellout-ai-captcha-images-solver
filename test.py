import os
import json
import time

from main import solution, overlay_images


def test_all():
    dir = "captchas"
    filenames = os.listdir(dir)
    with open("expected.json") as sample_file:
        sample = json.load(sample_file)

    pairs = list()
    s = set()
    for filename in sorted(filenames):
        captcha_number = "".join(filter(str.isdigit, filename.rstrip(".png")))

        if filename.endswith("png") or captcha_number in s:
            continue
        s.add(captcha_number)

        if captcha_number in sample:
            large_captcha_name = f"{dir}/ImgBig{captcha_number}.jpg"
            small_captcha_name = f"{dir}/ImgSmal{captcha_number}.jpg"

            start_time = time.time()

            res = solution(small_captcha_name, large_captcha_name)

            end_time = time.time()
            elapsed_time = end_time - start_time

            overlay_images(large_captcha_name, small_captcha_name, res, f"captchas/res{captcha_number}.png")

            print(
                f"Captcha {captcha_number}. Expected: {sample[captcha_number]}. Actual {res}. Elapsed time: {elapsed_time} seconds")
            assert abs(res - sample[captcha_number]) < 3, f"Captcha {captcha_number} assertion error"


if __name__ == "__main__":
    test_all()
