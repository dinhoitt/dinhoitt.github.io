---
layout: post
lang: en
title: "Basic Image Processing in C"
date:   2024-07-22T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I use C to invert colors, change brightness and rotate an image, one pixel at a time."
categories:
  - C
  - 신호-처리-이론
cover:  "/assets/post/Lena.png"
translation_key: '2024-07-22'
permalink: /en/posts/image-processing-c/
---

Last time we went over the C code for reading and writing RAW files. Today we’ll read a RAW file and try some basic image processing together, including inverting colors, adjusting brightness, and rotating an image. I’ll introduce the theory first, and then we’ll look at the C code.

Remember how I said in [Color Spaces](/en/posts/color-spaces/) that a pixel holds a value between 0 and 255? We saw that 0 is black, and the closer you get to 255, the whiter it gets. More generally, a value from 0 to 255 represents the intensity of a color. The closer to 255, the stronger that component is. In grayscale, it’s the intensity of white. In color, it’s the intensity of red, green, or blue.

# Inverting colors

We’ll use a grayscale image again for this exercise. Inverting a grayscale image means turning black into white and white into black. All we have to do is subtract each pixel value from 255!! A really simple idea.

# Adjusting brightness

We use pixel values to adjust brightness in grayscale images, too. Just increase or decrease the values. In this example I’ve adjusted the brightness of the whole image, but it’s pretty easy to change just the area you want!!

# Rotation

In the RAW file we’re using, pixels are stored from the upper left to the upper right, starting again on the left for the next row. Think of a matrix. We fill row 1 from column 1 to column n, then row 2 from column 1 to column n, and so on. (On a computer, though, we start at row 0 and column 0!!)

So if we change the order in which we store the pixels, we can rotate the image, right? I think this part will make more sense in code.

Let’s have a look.

The C code below allocates memory for the image data and performs the operations we just covered. I’ll skip the results this time 😁

```C
#define _CRT_SECURE_NO_WARNINGS
#include <stdio.h>  // Standard input and output functions
#include <stdlib.h> // Memory allocation and process control
#include <string.h> // String and memory operations

#define VER 512     // Image height
#define HOR 512     // Image width
#define F_SIZE (VER*HOR) // Total image size (height times width)

/* Function declarations */

unsigned char** alloc_pic_2d(int width, int height); // Declare the function that allocates memory for a 2D image array

int main() // Main function
{
    int i, j; // Declare loop counters


    unsigned char** ori_pic_2d = alloc_pic_2d(HOR, VER); // Allocate a 2D array for the original image
    unsigned char** inverted_pic_2d = alloc_pic_2d(HOR, VER); // Allocate a 2D array for the inverted image
    unsigned char** bright_pic_2d = alloc_pic_2d(HOR, VER); // Allocate a 2D array for the brightness-adjusted image
    unsigned char** rotate90_pic_2d = alloc_pic_2d(HOR, VER); // Allocate a 2D array for the image rotated 90 degrees
    unsigned char** rotate180_pic_2d = alloc_pic_2d(HOR, VER); // Allocate a 2D array for the image rotated 180 degrees
    unsigned char** rotate270_pic_2d = alloc_pic_2d(HOR, VER); // Allocate a 2D array for the image rotated 270 degrees
    unsigned char** rotateup_pic_2d = alloc_pic_2d(HOR, VER);
    unsigned char** rotateleft_pic_2d = alloc_pic_2d(HOR, VER);

    FILE * fin2, * fout2, * fout3, * fout4, * fout5, * fout6, *fout7, * fout8; // Declare file pointers


    fin2 = fopen("Lena_512.raw", "rb"); // Open the input file for binary reading
    fout2 = fopen("Lena_512_inverted.raw", "wb"); // Open the inverted image for binary writing
    fout3 = fopen("Lena_512_brighten.raw", "wb"); // Open the brightness-adjusted image for binary writing
    fout4 = fopen("Lena_512_rotate90.raw", "wb"); // Open the 90-degree rotation for binary writing
    fout5 = fopen("Lena_512_rotate180.raw", "wb"); // Open the 180-degree rotation for binary writing
    fout6 = fopen("Lena_512_rotate270.raw", "wb"); // Open the 270-degree rotation for binary writing
    fout7 = fopen("Lena_512_rotateup.raw", "wb"); // Open the vertically flipped image for binary writing
    fout8 = fopen("Lena_512_rotateleft.raw", "wb"); // Open the horizontally flipped image for binary writing

    /* Check that the input and output files opened successfully */
    if (!fin2) // Check if the second input file was not opened successfully
    {
        printf("ERROR :: File Can't Read\n"); // Print error message
        exit(1); // Exit the program with an error code
    }
    if (!fout2) // Check if the second output file was not opened successfully
    {
        printf("ERROR :: File Can't Save\n"); // Print error message
        exit(1); // Exit the program with an error code
    }
    if (!fout3) // Check if the third output file was not opened successfully
    {
        printf("ERROR :: File Can't Save\n"); // Print error message
        exit(1); // Exit the program with an error code
    }
    if (!fout4) // Check if the fourth output file was not opened successfully
    {
        printf("ERROR :: File Can't Save\n"); // Print error message
        exit(1); // Exit the program with an error code
    }if (!fout5) // Check if the fifth output file was not opened successfully
    {
        printf("ERROR :: File Can't Save\n"); // Print error message
        exit(1); // Exit the program with an error code
    }if (!fout6) // Check if the sixth output file was not opened successfully
    {
        printf("ERROR :: File Can't Save\n"); // Print error message
        exit(1); // Exit the program with an error code
    }

    /* Invert each pixel by subtracting its value from the maximum, 255 */
    for (j = 0; j < VER; j++) {
        fread(ori_pic_2d[j], sizeof(unsigned char), HOR, fin2);
        for (i = 0; i < HOR; i++) {
            inverted_pic_2d[j][i] = 255 - ori_pic_2d[j][i]; // Invert the color
        }
    }

    /* Adjust brightness by adding to or subtracting from each pixel, staying in the range 0 to 255 */
    for (j = 0; j < VER; j++)
    {
        fread(ori_pic_2d[i], sizeof(unsigned char), HOR, fin2);
        for (i = 0; i < HOR; i++)
        {
            int new_val = 50 + ori_pic_2d[j][i]; // Increase brightness by 50
            new_val = new_val > 255 ? 255 : (new_val < 0) ? 0 : new_val; //An unsigned char holds 0 to 255, so clamp larger values to 255 and negative values to 0
            bright_pic_2d[j][i] = new_val;
        }
    }

    /* Rotation. j is the row index and i is the column index */
    for (j = 0; j < VER; j++)
    {
        fread(ori_pic_2d[i], sizeof(unsigned char), HOR, fin2);
        for (i = 0; i < HOR; i++)
        {
            rotate90_pic_2d[j][i] = ori_pic_2d[(VER - 1) - i][j]; // Rotate 90 degrees
            rotate180_pic_2d[j][i] = ori_pic_2d[(VER - 1) - j][(HOR - 1) - i]; // Rotate 180 degrees
            rotate270_pic_2d[j][i] = ori_pic_2d[i][(VER - 1) - j]; // Rotate 270 degrees
            rotateup_pic_2d[j][i] = ori_pic_2d[(VER - 1) - j][i]; // Flip vertically
            rotateleft_pic_2d[j][i] = ori_pic_2d[j][(HOR - 1) - i]; // Flip horizontally
        }
    }

    /* Write the image data from the raw_image array */
    for (i = 0; i < VER; i++) {
        fwrite(inverted_pic_2d[i], sizeof(unsigned char), HOR, fout2);
        fwrite(bright_pic_2d[i], sizeof(unsigned char), HOR, fout3);
        fwrite(rotate90_pic_2d[i], sizeof(unsigned char), HOR, fout4);
        fwrite(rotate180_pic_2d[i], sizeof(unsigned char), HOR, fout5);
        fwrite(rotate270_pic_2d[i], sizeof(unsigned char), HOR, fout6);
        fwrite(rotateup_pic_2d[i], sizeof(unsigned char), HOR, fout7);
        fwrite(rotateleft_pic_2d[i], sizeof(unsigned char), HOR, fout8);

    }

    /* Close the files opened in binary mode */
    fclose(fin2);
    fclose(fout2);
    fclose(fout3);
    fclose(fout4);
    fclose(fout5);
    fclose(fout6);
    fclose(fout7);
    fclose(fout8);

    /* Release the allocated memory with free */
    for (i = 0; i < VER; i++) {
        free(ori_pic_2d[i]);
        free(inverted_pic_2d[i]);
        free(bright_pic_2d[i]);
        free(rotate90_pic_2d[i]);
        free(rotate180_pic_2d[i]);
        free(rotate270_pic_2d[i]);
        free(rotateup_pic_2d[i]);
        free(rotateleft_pic_2d[i]);
    }


    free(ori_pic_2d); // Free the original image pointer array
    free(inverted_pic_2d); // Free the inverted image pointer array
    free(bright_pic_2d); // Free the brightness-adjusted image pointer array
    free(rotate90_pic_2d); // Free the 90-degree rotation pointer array
    free(rotate180_pic_2d); // Free the 180-degree rotation pointer array
    free(rotate270_pic_2d); // Free the 270-degree rotation pointer array
    free(rotateup_pic_2d); // Free the vertically flipped image pointer array
    free(rotateleft_pic_2d); // Free the horizontally flipped image pointer array

    return 0; // Return success
}

// Here’s the function declared above

unsigned char** alloc_pic_2d(int width, int height) // Allocate a two-dimensional array
{
    unsigned char** pic;
    int i;

    if ((pic = (unsigned char**)calloc(width, sizeof(unsigned char*))) == NULL)
    {
        printf("\n malloc_picture : Picture structure \n");
        exit(1);
    }

    for (i = 0; i < height; i++)
    {
        if ((pic[i] = (unsigned char*)calloc(height, sizeof(unsigned char))) == NULL)
        {
            printf("\n malloc_picture : Picture structure \n");
            exit(1);
        }
    }
    return pic;
}
```
