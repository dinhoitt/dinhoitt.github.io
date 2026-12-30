---
layout: post
lang: en
title: "Converting Between RAW and YUV in C"
date:   2024-08-26T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I explain RGB and YUV conversion, compare 4:2:2 and 4:2:0 storage, and implement the conversions in C."
categories:
  - C
  - 신호-처리-이론
cover:  "/assets/post/lenacolour.png"
translation_key: '2024-08-26'
permalink: /en/posts/raw-yuv-conversion-c/
---

Today we’ll talk about YUV files and look at the code for converting RAW to YUV and YUV back to RAW.

The YUV color space was designed with human vision in mind.

- Our eyes are sensitive to brightness (Y) and relatively less sensitive to the color-difference signals (Cb and Cr).
- To take advantage of that, we can transform the RGB components into a YUV representation.

In this post, I’ll explain the color conversion formulas and two ways to store YUV data, 4:2:2 and 4:2:0.

## Conversion formulas

Here are the equations for converting between RGB and YUV.

### RGB → YUV

$$
Y = 0.257R' + 0.504G' + 0.098B' + 16
$$

$$
Cb = -0.148R' - 0.291G' + 0.439B' + 128
$$

$$
Cr = 0.439R' - 0.368G' - 0.071B' + 128
$$

### YUV → RGB

$$
R' = 1.164(Y - 16) + 1.596(Cr - 128)
$$

$$
G' = 1.164(Y - 16) - 0.813(Cr - 128) - 0.392(Cb - 128)
$$

$$
B' = 1.164(Y - 16) + 2.017(Cb - 128)
$$

- **Y (luma)** represents brightness. Extract just the Y component of a color YUV image and you’ll get a grayscale image.

- **Cb and Cr (chrominance)** represent the blue-difference and red-difference signals, respectively.

## YUV storage formats — 4:2:2 and 4:2:0

### YUV 422

- For every four Y samples, we store two Cb samples and two Cr samples.

- Each pair of horizontally adjacent pixels shares one Cb value and one Cr value.

### YUV 420

- For every four Y samples, we store one Cb sample and one Cr sample.

- A 2 × 2 block of pixels shares the Cb and Cr values. (Watch out, those four pixels aren’t all in one row!)

### Storage order

- In this example, the data is stored in the order **Y → Cb → Cr**.

- Our RAW and BMP files stored the components pixel by pixel. Here we write the entire Y plane, followed by all of Cb and then all of Cr.

## Why YUV saves space

With YUV we can reduce the number of Cb and Cr samples and still preserve much of the perceived quality. That saves a lot of space.
You might notice small differences depending on your image viewer, but given the way our eyes work, the resulting images can look just as good.

YUV and formats like 4:2:2 and 4:2:0 are widely used in video compression and transmission. Understanding how the conversion and storage work helps explain how we can reduce file sizes so effectively with little visible loss in quality. You can see the reduction in the results below.

<img src="/assets/post/yuvtoraw_result.png">

I’ll wrap up today’s post by sharing the C code.

## RAW TO YUV

```C
#define _CRT_SECURE_NO_WARNINGS
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define VER 256     // Image height
#define HOR 256     // Image width

void raw_to_YUV422(unsigned char input[][HOR * 3], unsigned char output[][HOR / 2], FILE* fout); // Convert an RGB image to YUV 4:2:2
void raw_to_YUV420(unsigned char input[][HOR * 3], unsigned char output[][HOR / 2], FILE* fout); // Convert an RGB image to YUV 4:2:0

int main() {
    unsigned char(*input)[HOR * 3] = (unsigned char(*)[HOR * 3])malloc(VER * HOR * 3 * sizeof(unsigned char)); // Allocate memory for the RGB image data
    unsigned char(*outputUV)[HOR / 2] = (unsigned char(*)[HOR / 2])malloc(VER * HOR / 2 * sizeof(unsigned char)); // Allocate memory for the U and V components used in conversion

    if (!input || !outputUV) { // Check that memory allocation succeeded
        perror("Memory allocation failed\n");
        return 1;
    }

    FILE* fin, * fout422, * fout420; // Declare file pointers
    fin = fopen("Lena_Color.raw", "rb"); // Open the input RGB file
    if (!fin) { // Check whether opening the file failed
        perror("Unable to open input file\n");
        return 1;
    }
    fread(input[0], sizeof(unsigned char), VER * HOR * 3, fin); // Read RGB data from the input file
    fclose(fin);

    fout422 = fopen("Lena_Color422.yuv", "wb"); // Open the YUV 4:2:2 output file
    if (!fout422) { // Check whether opening the file failed
        perror("Unable to open output file for YUV 4:2:2\n");
        return 1;
    }
    raw_to_YUV422(input, outputUV, fout422); // Convert RGB to YUV 4:2:2 and write it to the file
    fclose(fout422);

    fout420 = fopen("Lena_Color420.yuv", "wb"); // Open the YUV 4:2:0 output file
    if (!fout420) {
        perror("Unable to open output file for YUV 4:2:0\n");
        return 1;
    }
    raw_to_YUV420(input, outputUV, fout420); // Convert RGB to YUV 4:2:0 and write it to the file
    fclose(fout420);

    // Free the allocated memory
    free(input);
    free(outputUV);

    return 0;
}

void raw_to_YUV422(unsigned char input[][HOR * 3], unsigned char outputUV[][HOR / 2], FILE* fout) { // Convert RGB to YUV 4:2:2
    unsigned char Y, U, V; // Declare variables for the Y, U, and V components

    // Write the Y values
    for (int j = 0; j < VER; j++) {
        for (int i = 0; i < HOR * 3; i += 3) {
            // Calculate Y from RGB and write it to the file
            Y = (unsigned char)(0.257 * input[j][i] + 0.504 * input[j][i + 1] + 0.098 * input[j][i + 2] + 16);

            fwrite(&Y, sizeof(unsigned char), 1, fout);

        }

    }

    // Write U and V values with 2:1 horizontal subsampling
    for (int j = 0; j < VER; j++) {
        for (int i = 0; i < HOR * 3; i += 6) {
            // Calculate U from RGB and write it to the file
            U = (unsigned char)(-0.148 * (input[j][i] + input[j][i + 3]) / 2 - 0.291 * (input[j][i + 1] + input[j][i + 4]) / 2 + 0.439 * (input[j][i + 2] + input[j][i + 5]) / 2 + 128);

            // Calculate V from RGB and store it for later
            V = (unsigned char)(0.439 * (input[j][i] + input[j][i + 3]) / 2 - 0.368 * (input[j][i + 1] + input[j][i + 4]) / 2 - 0.071 * (input[j][i + 2] + input[j][i + 5]) / 2 + 128);

            fwrite(&U, sizeof(unsigned char), 1, fout);
            outputUV[j][i / 6] = V;

        }
    }
    // Write the V values
    for (int j = 0; j < VER; j++) {
        fwrite(outputUV[j], sizeof(unsigned char), HOR / 2, fout);
    }

}

void raw_to_YUV420(unsigned char input[][HOR * 3], unsigned char outputUV[][HOR / 2], FILE* fout) { // Convert RGB to YUV 4:2:0
    unsigned char Y, U, V; // Declare variables for the Y, U, and V components
    // Write the Y values
    for (int j = 0; j < VER; j++) {
        for (int i = 0; i < HOR * 3; i += 3) {
            Y = (unsigned char)(0.257 * input[j][i] + 0.504 * input[j][i + 1] + 0.098 * input[j][i + 2] + 16);

            fwrite(&Y, sizeof(unsigned char), 1, fout);

        }

    }

    // Write U and V values with 2:1 horizontal and vertical subsampling
    for (int j = 0; j < VER; j += 2) {
        for (int i = 0; i < HOR * 3; i += 6) {
            // Calculate U from RGB and write it to the file
            U = (unsigned char)(-0.148 * (input[j][i] + input[j][i + 3] + input[j + 1][i] + input[j + 1][i + 3]) / 4 - 0.291 * (input[j][i + 1] + input[j][i + 4] + input[j + 1][i + 1] + input[j + 1][i + 4]) / 4 + 0.439 * (input[j][i + 2] + input[j][i + 5] + input[j + 1][i + 2] + input[j + 1][i + 5]) / 4 + 128);

            // Calculate V from RGB and store it for later
            V = (unsigned char)(0.439 * (input[j][i] + input[j][i + 3] + input[j + 1][i] + input[j + 1][i + 3]) / 4 - 0.368 * (input[j][i + 1] + input[j][i + 4] + input[j + 1][i + 1] + input[j + 1][i + 4]) / 4 - 0.071 * (input[j][i + 2] + input[j][i + 5] + input[j + 1][i + 2] + input[j + 1][i + 5]) / 4 + 128);

            fwrite(&U, sizeof(unsigned char), 1, fout);
            outputUV[j / 2][i / 6] = V; // Save V to write after U
        }
    }
    // Write the V values
    for (int j = 0; j < VER / 2; j++) {

        fwrite(outputUV[j], sizeof(unsigned char), HOR / 2, fout);
    }

}

```

---------------------

## YUV TO RAW

```C
#define _CRT_SECURE_NO_WARNINGS
#include <stdio.h>
#include <stdlib.h>

#define VER 256     // Image height
#define HOR 256     // Image width

void YUV_to_RGB(int Y, int U, int V, unsigned char* R, unsigned char* G, unsigned char* B);
void YUV422_to_raw(unsigned char inputY[][HOR], unsigned char inputU[][HOR / 2], unsigned char inputV[][HOR / 2], unsigned char output[][HOR * 3]);
void YUV420_to_raw(unsigned char inputY[][HOR], unsigned char inputU[][HOR / 2], unsigned char inputV[][HOR / 2], unsigned char output[][HOR * 3]);

int main() {
    unsigned char(*inputY)[HOR] = (unsigned char(*)[HOR])malloc(VER * HOR * sizeof(unsigned char)); // Allocate memory for the Y array
    unsigned char(*inputU)[HOR / 2] = (unsigned char(*)[HOR / 2])malloc(VER / 2 * HOR / 2 * sizeof(unsigned char)); // Allocate memory for the 4:2:0 U array
    unsigned char(*inputV)[HOR / 2] = (unsigned char(*)[HOR / 2])malloc(VER / 2 * HOR / 2 * sizeof(unsigned char)); // Allocate memory for the 4:2:0 V array
    unsigned char(*inputU2)[HOR / 2] = (unsigned char(*)[HOR / 2])malloc(VER * HOR / 2 * sizeof(unsigned char)); // Allocate memory for the 4:2:2 U array
    unsigned char(*inputV2)[HOR / 2] = (unsigned char(*)[HOR / 2])malloc(VER * HOR / 2 * sizeof(unsigned char)); // Allocate memory for the 4:2:2 V array
    unsigned char(*output)[HOR * 3] = (unsigned char(*)[HOR * 3])malloc(VER * HOR * 3 * sizeof(unsigned char)); // Allocate memory for the output array

    if (!inputY || !inputU || !inputV || !output) {
        perror("Memory allocation failed\n");
        return 1;
    }

    // Read the YUV 4:2:2 file
    FILE* fin422 = fopen("YUV422_Lena_Color.yuv", "rb"); //Open YUV422_Lena_Color.yuv for reading
    if (!fin422) {
        perror("Unable to open input YUV422 file\n");
        return 1;
    }
    fread(inputY[0], sizeof(unsigned char), VER * HOR, fin422); // Read 4:2:2 Y values
    fread(inputU2[0], sizeof(unsigned char), VER * HOR / 2, fin422); // Read 4:2:2 U values
    fread(inputV2[0], sizeof(unsigned char), VER * HOR / 2, fin422); // Read 4:2:2 V values
    fclose(fin422);

    FILE* fout = fopen("Lena_Color_From_YUV422.raw", "wb"); // Open the converted 4:2:2 output file for writing
    if (!fout) {
        perror("Unable to open output raw file from YUV422\n");
        return 1;
    }
    YUV422_to_raw(inputY, inputU2, inputV2, output); // Convert YUV 4:2:2 to RAW
    fwrite(output[0], sizeof(unsigned char), VER * HOR * 3, fout); // Write the file
    fclose(fout);

    // Read the YUV 4:2:0 file
    FILE* fin420 = fopen("YUV420_Lena_Color.yuv", "rb"); //Open YUV420_Lena_Color.yuv for reading
    if (!fin420) {
        perror("Unable to open input YUV420 file\n");
        return 1;
    }
    fread(inputY[0], sizeof(unsigned char), VER * HOR, fin420); // Read 4:2:0 Y values
    fread(inputU[0], sizeof(unsigned char), VER / 2 * HOR / 2, fin420); // Read 4:2:0 U values
    fread(inputV[0], sizeof(unsigned char), VER / 2 * HOR / 2, fin420); // Read 4:2:0 V values
    fclose(fin420);

    fout = fopen("Lena_Color_From_YUV420.raw", "wb"); // Open the converted 4:2:0 output file for writing
    if (!fout) {
        perror("Unable to open output raw file from YUV420\n");
        return 1;
    }
    YUV420_to_raw(inputY, inputU, inputV, output); //Convert YUV to RAW
    fwrite(output[0], sizeof(unsigned char), VER * HOR * 3, fout); // Write the file
    fclose(fout);

    free(inputY);
    free(inputU);
    free(inputV);
    free(output);

    return 0;
}


void YUV_to_RGB(int Y, int U, int V, unsigned char* R, unsigned char* G, unsigned char* B) { // YUV-to-RGB conversion formulas
    int R_temp = (int)(1.164 * (Y - 16) + 1.596 * (V - 128));
    int G_temp = (int)(1.164 * (Y - 16) - 0.813 * (V - 128) - 0.392 * (U - 128));
    int B_temp = (int)(1.164 * (Y - 16) + 2.017 * (U - 128));

    // Clamp values to the allowed range
    *R = (unsigned char)(R_temp < 0 ? 0 : R_temp > 255 ? 255 : R_temp);
    *G = (unsigned char)(G_temp < 0 ? 0 : G_temp > 255 ? 255 : G_temp);
    *B = (unsigned char)(B_temp < 0 ? 0 : B_temp > 255 ? 255 : B_temp);
}

void YUV422_to_raw(unsigned char inputY[][HOR], unsigned char inputU[][HOR / 2], unsigned char inputV[][HOR / 2], unsigned char output[][HOR * 3]) {
    for (int j = 0; j < VER; j++) {
        for (int i = 0; i < HOR; i += 2) {

            int Y1 = inputY[j][i];
            int Y2 = inputY[j][i + 1];
            int U = inputU[j][i / 2];
            int V = inputV[j][i / 2];

            unsigned char R, G, B;
            YUV_to_RGB(Y1, U, V, &R, &G, &B);
            output[j][i * 3] = R;
            output[j][i * 3 + 1] = G;
            output[j][i * 3 + 2] = B;

            YUV_to_RGB(Y2, U, V, &R, &G, &B);
            output[j][(i + 1) * 3] = R;
            output[j][(i + 1) * 3 + 1] = G;
            output[j][(i + 1) * 3 + 2] = B;
        }
    }
}

void YUV420_to_raw(unsigned char inputY[][HOR], unsigned char inputU[][HOR / 2], unsigned char inputV[][HOR / 2], unsigned char output[][HOR * 3]) {
    for (int j = 0; j < VER; j += 2) {
        for (int i = 0; i < HOR; i += 2) {
            int U = inputU[j / 2][i / 2];
            int V = inputV[j / 2][i / 2];

            for (int y = 0; y < 2; ++y) {
                for (int x = 0; x < 2; ++x) {
                    int Y = inputY[j + y][i + x];
                    unsigned char R, G, B;
                    YUV_to_RGB(Y, U, V, &R, &G, &B);
                    output[j + y][(i + x) * 3] = R;
                    output[j + y][(i + x) * 3 + 1] = G;
                    output[j + y][(i + x) * 3 + 2] = B;
                }
            }
        }
    }
}

```
