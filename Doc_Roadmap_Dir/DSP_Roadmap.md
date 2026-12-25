
# DSP Roadmap

## Table of Contents

- [DSP Roadmap](#dsp-roadmap)
  - [Table of Contents](#table-of-contents)
  - [Context](#context)
  - [Starting point: Fourier Analysis](#starting-point-fourier-analysis)
  - [Tools Side](#tools-side)

## Context

This document presents a general roadmap for this DSP repository.

Points explained are:

- From where to start, and dependencies
- code and script explanation:
  - input/output
  - limitation of the code
  - Some TODO and general planning 
  - ....

## Starting point: Fourier Analysis

The starting point of this repo is [`Fourier_Analysis_2`](../Fourier_Analysis_2/) directory

It contains essential info about DSP in general, which are used in all future topics (Tools side (convolution, correlation,...) and system side (filter desing,...))

<u>Essential info:</u>

- sampling /generating a signal
- wokring with `fft()` to comput spectrum
- Paramter organisation for the simulation (input(B,N,Fs)and output)
- Class orgnanisation (implementation and programming side)

`Fourier_Analysis` (old one) contains some old work, I will revisit later through my work.

## Tools Side

TODO: to see later how to fill it

- possible start: Z-transfrom
- then move to convolution and correlation
