---
layout: post
lang: en
title: "Converting Between RAW and BMP in C"
date:   2024-08-19T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I work through RAW and BMP image formats and write C code to convert files in both directions."
categories:
  - C
  - 신호-처리-이론
cover:  "/assets/post/lenacolour.png"
translation_key: '2024-08-19'
permalink: /en/posts/raw-bmp-conversion-c/
---

Today I’ll explain the BMP file format, and then we’ll use C to convert a RAW file to BMP and a BMP file back to RAW.

# What’s a RAW file?

We’ve been working with RAW files for a while now!! Think about what the word “raw” means. The RAW files we’re using contain data that hasn’t been compressed or processed. We keep the original image as it is, so we don’t lose image quality. The downside is that the files are pretty big.

It’s the simplest kind of file, with just the pixel values and no header. In an 8-bit grayscale image, each pixel takes up one byte, and we start storing values at the top left.

For a color image, we store one byte each for red, green, and blue, in that order. That adds up to three bytes per pixel.

# What’s a BMP file?

A BMP file has a header. There are different kinds of BMP files depending on the number of bits used per pixel. Since 24-bit BMPs are common, I’ll use that format for my explanation.

The 24-bit BMP we’ll use has two header structures, _BITMAPFILEHEADER_ and _BITMAPINFOHEADER_.

- __BITMAPFILEHEADER__ contains information like the file size and type. Here’s a closer look.

<img src="/assets/post/bmp1.png">

- __BITMAPINFOHEADER__ contains the image width, height, bit depth, and so on. Here are the details.

<img src="/assets/post/bmp2.png">

In a BMP, the pixel data follows the headers. Here’s where you need to be careful. Our RAW file goes from the top left to the bottom right, storing R, G, B, R, G, B... The BMP here goes from the bottom left to the top right, storing B, G, R, B, G, R...

<img src="/assets/post/bmp3.png">

There’s one more thing to watch out for!! BMP scanlines need to be aligned to four-byte boundaries in memory. That means the stored width of each row in bytes needs to be a multiple of four, with padding if necessary. The Lena_color image I used is 256 × 256, so I didn’t have to worry about it here. Still, it’s worth remembering.

Here’s today’s C code. I’ve added comments line by line, so I’ll let them do the explaining. Thanks for reading!! 😁

Let’s start with RAW to BMP.

```C
#define _CRT_SECURE_NO_WARNINGS
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#pragma pack(push, 1)            // Align structure members on one-byte boundaries

// Define the bitmap file header structure
typedef struct {
    unsigned short bfType;       // File type (the letters 'BM')
    unsigned int bfSize;         // Total file size
    unsigned short bfReserved1;  // Reserved (unused)
    unsigned short bfReserved2;  // Reserved (unused)
    unsigned int bfOffBits;      // Offset of the bitmap data after the headers
} BITMAPFILEHEADER;

// Define the bitmap information header structure
typedef struct {
    unsigned int biSize;         // Size of this structure
    int biWidth;                 // Image width in pixels
    int biHeight;                // Image height in pixels
    unsigned short biPlanes;     // Number of color planes (always 1)
    unsigned short biBitCount;   // Bits per pixel (24 for a 24-bit image)
    unsigned int biCompression;  // Compression method (0 for no compression)
    unsigned int biSizeImage;    // Image size (may be 0 for uncompressed data)
    int biXPelsPerMeter;         // Horizontal resolution in pixels per meter
    int biYPelsPerMeter;         // Vertical resolution in pixels per meter
    unsigned int biClrUsed;      // Number of colors used (0 for the default)
    unsigned int biClrImportant; // Number of important colors (0 if all are important)
} BITMAPINFOHEADER;

#pragma pack(pop)                // Restore the original alignment

// Declare the vertical flip function, defined below
void change(unsigned char* Image);

// Save a BMP file
void save_bmp(const char* filename, unsigned char* input, int width, int height) {
    BITMAPFILEHEADER bfh;        // Bitmap file header
    BITMAPINFOHEADER bih;        // Bitmap information header

    // Initialize BITMAPFILEHEADER
    bfh.bfOffBits = sizeof(BITMAPFILEHEADER) + sizeof(BITMAPINFOHEADER); // Calculate the offset of the pixel data
    bfh.bfSize = width * height * 3 + bfh.bfOffBits; // Calculate total file size, including the pixels
    bfh.bfType = 0x4D42; // Two-byte bitmap signature 'BM'
    bfh.bfReserved1 = 0; // Reserved (always 0)
    bfh.bfReserved2 = 0; // Reserved (always 0)

    // Initialize BITMAPINFOHEADER
    bih.biSize = sizeof(BITMAPINFOHEADER); // Set the information header size
    bih.biWidth = width; // Set the image width
    bih.biHeight = height; // Set the image height
    bih.biPlanes = 1; // Set the number of planes (always 1)
    bih.biBitCount = 24; // Bits per pixel for a 24-bit color image
    bih.biCompression = 0; // No compression
    bih.biSizeImage = 0; // Image size (0 for this uncompressed image)
    bih.biXPelsPerMeter = 0; // Horizontal resolution in pixels per meter (default 0)
    bih.biYPelsPerMeter = 0; // Vertical resolution in pixels per meter (default 0)
    bih.biClrUsed = 0; // Number of colors used (0 for all colors)
    bih.biClrImportant = 0; // Number of important colors (0 if all are important)

    FILE* file = fopen(filename, "wb"); // Open the BMP file for writing
    if (!file) { // Handle an error opening the file
        perror("Could not open file");
        return;
    }

    fwrite(&bfh, sizeof(bfh), 1, file); // Write the file header
    fwrite(&bih, sizeof(bih), 1, file); // Write the information header

    // Process the image data and write it to the file
    for (int i = 0; i < height; i++) {
        for (int j = 0; j < width; j++) {
            unsigned char output[3];
            output[0] = input[(i * width + j) * 3 + 2]; // Swap the red and blue channels to convert RGB to BGR
            output[1] = input[(i * width + j) * 3 + 1];
            output[2] = input[(i * width + j) * 3 + 0];
            fwrite(output, sizeof(output), 1, file); // Write the converted pixel data
        }
    }

    fclose(file); // Close the file
}

int main() {
    int width = 256; // Set the width of the Lena image
    int height = 256; // Set the height of the Lena image

    // Allocate memory for the original image data
    unsigned char* input = (unsigned char*)malloc(width * height * 3); // Three bytes per pixel
    if (input == NULL) { // Handle an allocation failure
        perror("Memory allocation failed");
        return 1;
    }

    // Open the RAW file to read the image data
    FILE* rawFile = fopen("Lena_Color.raw", "rb"); // Open the original RAW image for reading
    if (!rawFile) { // Handle an error opening the file
        perror("Could not open raw file");
        free(input); // Free the allocated memory
        return 1;
    }

    // Read the RAW image data into the input array
    fread(input, sizeof(unsigned char), width * height * 3, rawFile); // Read the image data
    fclose(rawFile); // Close the file

    // Flip the image vertically
    change(input);

    // Save the processed image as a BMP file
    save_bmp("Lena_Copy.bmp", input, width, height);

    // Free the allocated memory
    free(input);

    return 0;
}

// Flip the image vertically
void change(unsigned char* Image)
{
    unsigned int i, j, ch;
    for (i = 0; i < 256 / 2; i++) // Iterate over only half the rows for the vertical flip
        for (j = 0; j < 768; j++) // Loop over a row of pixel data (256 * 3 = 768 bytes)
        {
            ch = Image[i * 768 + j]; // Save the upper pixel value temporarily
            Image[i * 768 + j] = Image[(256 - i - 1) * 768 + j]; // Replace the upper pixel with the lower pixel
            Image[(256 - i - 1) * 768 + j] = ch; // Replace the lower pixel with the saved upper pixel
        }
}
```

And here’s BMP to RAW.

```C
#define _CRT_SECURE_NO_WARNINGS

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define VER 256  // Image height
#define HOR 256  // Image width
#define F_SIZE (VER*HOR)  // Total number of pixels
#define T_SIZE 256*256*3  // Total bytes in a 256 x 256, 24-bit RGB image

#define BI_RGB 0  // Define BI_RGB as 0 if it has not been defined


#pragma pack(push, 1)  // Align structure members on one-byte boundaries

// Define the bitmap file header structure
typedef struct {
    unsigned short bfType;       // File type (BMP files start with 'BM')
    unsigned int bfSize;         // Total file size in bytes
    unsigned short bfReserved1;  // Reserved (unused)
    unsigned short bfReserved2;  // Reserved (unused)
    unsigned int bfOffBits;      // Offset of the bitmap data
} BITMAPFILEHEADER;

// Define the bitmap information header structure
typedef struct {
    unsigned int biSize;         // Size of the information header
    int biWidth;                 // Image width in pixels
    int biHeight;                // Image height in pixels
    unsigned short biPlanes;     // Number of color planes (always 1)
    unsigned short biBitCount;   // Bits per pixel (24 for 24-bit color)
    unsigned int biCompression;  // Compression method (0 for no compression)
    unsigned int biSizeImage;    // Size of the image data in bytes
    int biXPelsPerMeter;         // Horizontal resolution in pixels per meter
    int biYPelsPerMeter;         // Vertical resolution in pixels per meter
    unsigned int biClrUsed;      // Number of colors used (0 for the default)
    unsigned int biClrImportant; // Number of important colors (0 if all are important)
} BITMAPINFOHEADER;
#pragma pack(pop)  // Restore the original structure alignment

unsigned char* alloc_pic(int SIZE);  // Memory allocation function
void change(unsigned char* Image);   // Vertical flip function

int main() {
    FILE* fin, * fout;
    fin = fopen("Lena_Color.bmp", "rb");  // Open the input BMP file for reading
    fout = fopen("Lena_Color_modi.raw", "wb");  // Open the output RAW file for writing

    if (!fin || !fout) {  // Handle an error opening a file
        perror("Error opening file");
        return 1;
    }

    BITMAPFILEHEADER bh;  // Bitmap file header
    BITMAPINFOHEADER bi;  // Bitmap information header

    fread(&bh, sizeof(BITMAPFILEHEADER), 1, fin);  // Read the BMP file header
    fread(&bi, sizeof(BITMAPINFOHEADER), 1, fin);  // Read the BMP information header

    if (bh.bfType != 0x4D42) {  // Reject files without the 'BM' signature
        printf("Not a valid BMP file\n");
        return 1;
    }

    unsigned char* input = alloc_pic(bi.biSizeImage);  // Allocate memory for the input image
    unsigned char* output = alloc_pic(256 * 256 * 3);  // Allocate memory for the output image

    fread((void*)input, sizeof(unsigned char), bi.biSizeImage, fin);  // Read the image data from the input file

    // Convert BGR to RGB
    for (int i = 0; i < VER * HOR * 3; i += 3) {
        output[i] = input[i + 2];    // Blue -> Red
        output[i + 1] = input[i + 1];  // Keep the green channel unchanged
        output[i + 2] = input[i];    // Red -> Blue
    }

    change(output);  // Flip the image vertically

    fwrite((void*)output, sizeof(unsigned char), 256 * 256 * 3, fout);  // Save the converted image as a RAW file

    fclose(fin);  // Close the input file
    fclose(fout); // Close the output file

    return 0;
}

// Flip the image vertically
void change(unsigned char* Image) {
    unsigned int i, j, ch;
    for (i = 0; i < VER / 2; i++) {  // Iterate over only half the rows for the vertical flip
        for (j = 0; j < HOR * 3; j++) {  // Loop over the RGB values of each pixel
            ch = Image[i * HOR * 3 + j];  // Save the upper pixel temporarily
            Image[i * HOR * 3 + j] = Image[(VER - i - 1) * HOR * 3 + j];  // Replace the upper pixel with the lower pixel
            Image[(VER - i - 1) * HOR * 3 + j] = ch;  // Replace the lower pixel with the saved upper pixel
        }
    }
}

// Allocate memory
unsigned char* alloc_pic(int SIZE) {
    unsigned char* pic;
    if ((pic = (unsigned char*)calloc(SIZE, sizeof(unsigned char))) == NULL) {  // Allocate SIZE bytes
        printf("\n malloc_picture : Picture structure \n");  // Print an error message if allocation fails
        exit(1);  // Exit the program
    }
    return pic;  // Return a pointer to the allocated memory
}
```
