---
layout: post
lang: en
title: "Color Spaces"
date:   2024-07-01T14:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "What do pixel values represent? I look at color spaces and how to work with individual color channels in C."
categories:
  - C
  - 신호-처리-이론
cover:  "/assets/post/색공간.png"
translation_key: '2024-07-01'
permalink: /en/posts/color-spaces/
---

Hi everyone 😊😊 Today we’re going to cover a bit of basic image signal processing, focusing on color spaces. At the end, we’ll try a quick exercise in C to get a feel for grayscale.

1. Image basics

    __Pixels__

    An image is a rectangular grid of tiny picture elements called pixels. Each pixel is a little rectangle of one color, and we can express the size of the whole image as height in pixels × width in pixels. In our 8-bit example, a pixel can hold a value from 0 to 255. That value determines the information the pixel carries.

    __Resolution__

    Resolution is what we often mean when we talk about image quality or sharpness. It tells us how much detail an image can show. We often express it as the number of pixels or dots in an inch, using units like PPI and DPI. Higher resolution means we can use smaller pixels to produce a more detailed, natural-looking image.

2. Color spaces

    A color space is a way of representing a pixel’s color with numbers. Common examples include grayscale, RGB, YUV, and HSV.

    __Grayscale__

    Grayscale images represent the amount of light at each pixel with a single sample. Since we’re storing intensity alone, the image is monochrome, ranging from black at the lowest intensity to white at the highest.

    Remember how I said a pixel can have a value between 0 and 255? In grayscale, 0 is black and 255 is white.

    __YUV__

    YUV represents color with luma (Y), a blue-difference component (U), and a red-difference component (V). Receive only the Y signal and you get a black-and-white image. YUV dates back to the introduction of color TV and is also used in image compression. I’ll get into the details another time.

    <img src="/assets/post/색공간.png">

    __RGB__

    RGB uses the three primary colors of light, red (R), green (G), and blue (B). There are formulas for converting from YUV to RGB and from RGB to YUV. I’ll leave it at that for today and cover the conversions in C in a later post 😉

3. Grayscale in C

    Let’s get a better feel for pixels and grayscale by writing some C. We’ll create a RAW file that shows us at a glance how grayscale works.

    ```C
    #define _CRT_SECURE_NO_WARNINGS // Suppress warnings about potentially unsafe functions such as fopen.

    #include <stdio.h> // Standard I/O library for file operations.
    #include <stdlib.h> // Standard library for memory allocation and process control.

    int main()

    {
        unsigned char raw_image[512][512]; // Declare a 2D array of unsigned characters to hold the image data.


        for (int i = 0; i < 512; i++) {// Loop through the rows of the image.


            for (int j = 0; j < 300; j++) {
                // Loop over the first 300 columns of this row to create a gradient.

                float gradient = (float)j / 299;
                // Normalize the column index to [0, 1] to calculate the gradient.

                raw_image[i][j] = (unsigned char)(gradient * 255);
                // Scale the gradient to [0, 255] and assign it to the pixel.
            }

            // Set the remaining columns to white.
            for (int j = 300; j < 512; j++) {
                // Loop over the rest of the row, starting at column 300.

                raw_image[i][j] = 255;
                // Set each remaining pixel to 255, which represents white in grayscale.
            }
        }

        FILE* outfile = fopen("raw_image_example.raw", "wb");
        //Open the output file for writing in binary mode. wb means write binary.

        if (!outfile) {
            // Check whether the file opened successfully.

            perror("Error opening file");
            // Print an error message if it failed.

            return 0;

        }

        fwrite(raw_image, sizeof(unsigned char), sizeof(raw_image), outfile);
        // Write the image data from the raw_image array.

        fclose(outfile);
        // Closes the file.

        return 0;
    }
    ```

    This code simply assigns values from 0 to 255 in sequence to a 2D array to make a grayscale image. All we’ve drawn here is a gradient, but if we were more deliberate about the values we assigned, we could draw an actual black-and-white picture, right?? I’ve tried to comment on each line of code in as much detail as possible.

    Here’s what I got when I ran the code.

    <img src="/assets/post/그레이스케일.png">

    As we saw earlier, a pixel value of 0 is black and 255 is white. With a gradient, you’d expect the values to increase in order from 0 to 255, right? Here are the values stored in the pixels of the image above.

    <img src="/assets/post/그레이스케일2.png">

Today’s topic was so light and easy that I almost feel silly calling it image signal processing theory. We also tried it out in C to see how it works. I’ll be back with more on C and image signal processing!! ☺☺
