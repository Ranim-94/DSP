"""
spectrum_sim.py -- Python port of matlab_scripts/Experiments/Spectrum_Sim.m

Simulates the sampling of a test signal, computes its spectrum with the FFT
and plots the signal in the time and frequency domains.

Usage
-----
    sim = SpectrumSim(choice_signal="sinc", bandwidth_Hz=30)
    sim.run()
    plt.show()
"""

import shutil
import subprocess
import warnings

from dataclasses import dataclass, field
from typing import ClassVar, Optional

import numpy as np
import matplotlib.pyplot as plt
from scipy import signal as sps


@dataclass
class SpectrumSim:
    # ---- Signal parameters (public, like the MATLAB "properties" block) ----
    choice_signal: str = "sinc"
    # sin, sum_of_sinusoids_2, sum_of_sinusoids_3, sinc, sinc_square, periodic_rect
    bandwidth_Hz: float = 30.0       # signal bandwidth in Hz
    signal_amp: float = 1.0          # signal amplitude

    # ---- Sampling parameters ----
    oversampling_factor: float = 5.0  # Fs = oversampling_factor*B (must be > 2)
    nb_samples: int = 800
    zero_padd: bool = True            # zero padding before fft

    # ---- Display parameters ----
    time_scale: float = 1e3           # 1 -> s, 1e3 -> ms
    logging: bool = True
    use_latex: bool = True            # True -> real LaTeX, False -> built-in LaTeX-like font

    # ---- Constant (MATLAB: properties (Constant)) ----
    SIGNAL_LIST: ClassVar[tuple] = ("sin", "sum_of_sinusoids_2", "sum_of_sinusoids_3",
                                    "sinc", "sinc_square", "periodic_rect")

    # ---- Results (MATLAB: properties (SetAccess = private)) ----
    # init=False: not constructor arguments; repr=False: keep print(sim) short
    _time_axis: Optional[np.ndarray] = field(default=None, init=False, repr=False)
    _sig_sampled: Optional[np.ndarray] = field(default=None, init=False, repr=False)
    _spectr: Optional[np.ndarray] = field(default=None, init=False, repr=False)
    _freq_bins: Optional[np.ndarray] = field(default=None, init=False, repr=False)
    _length_fft: Optional[int] = field(default=None, init=False, repr=False)
    _freq_step: Optional[int] = field(default=None, init=False, repr=False)
    
    _unit_time: Optional[str] = field(default=None, init=False, repr=False)

    # ------------------------------------------------------------------
    # Constructor validation (MATLAB: arguments block with validators)
    # ------------------------------------------------------------------
    def __post_init__(self):
        # The dataclass writes __init__ for us (the name=value constructor);
        # __post_init__ runs right after it.
        self._validate()

    def _validate(self)->None:
        
        """
        Make sure that setup parameters are correct
        and we don't enter some wrong or an illogical values
        """
        
        if self.choice_signal not in self.SIGNAL_LIST:
            raise ValueError(f'Unknown signal "{self.choice_signal}". '
                             f"Choose one of {self.SIGNAL_LIST}")
        if self.bandwidth_Hz <= 0:
            raise ValueError("bandwidth_Hz must be positive")
        if self.oversampling_factor <= 2:
            raise ValueError("oversampling_factor must be > 2 (Nyquist)")
        # 1e-6: accept tiny floating point errors, such as 28.999999999999996
        if abs(self.nb_samples - round(self.nb_samples)) > 1e-6 or round(self.nb_samples) < 1:
            raise ValueError("nb_samples must be a positive integer")
        if self.time_scale <= 0:
            raise ValueError("time_scale must be positive")
        
        # float -> int (400.0 -> 400): the FFT length must be an int
        self.nb_samples = round(self.nb_samples)

    # ------------------------------------------------------------------
    # Dependent property (MATLAB: properties (Dependent) + get.fs)
    # ------------------------------------------------------------------
    @property
    def fs(self) -> float:
        
        """Sampling frequency in Hz, recomputed on every read.
        
        Fs = m x B, where m (oversampling_factor) is a positive integer
        
        """
        return self.oversampling_factor * self.bandwidth_Hz
    
    
    @property
    def unit_time(self):
        # extracting unit
        self._unit_time = {1: "s", 1e3: "ms"}.get(self.time_scale, 
                                       f"x{1 / self.time_scale:g} s")
        
        return self._unit_time
    
    
    
    

    # ------------------------------------------------------------------
    # Read-only results (MATLAB: SetAccess = private)
    # A @property without a setter: sim.spectr works, sim.spectr = x fails.
    # ------------------------------------------------------------------
    @property
    def time_axis(self):
        return self._time_axis

    @property
    def sig_sampled(self):
        return self._sig_sampled

    @property
    def spectr(self):
        return self._spectr

    @property
    def freq_bins(self):
        return self._freq_bins

    @property
    def length_fft(self):
        return self._length_fft

    # ------------------------------------------------------------------
    # Public methods
    # ------------------------------------------------------------------
    def run(self):
        
        """
        - usually I use run() when I need a simulation result
        for 1 time
        
        - Example: choose a signal with some B, N and Fs
        then get the signal, spectrum and their plots
        
        - If I want to study the effect of some parameters, let's 
        say Fs with fix B and T (time window), I use the 
        methods individually better
        """
        
        
        self.generate_signal()
        
        if self.logging:
            
            self.log_time()
  
        self.compute_spectrum()
        
        if self.logging:
            
            self.log_freq()
        
        self.plot_time_signal()
        
        self.plot_spectrum()

    def generate_signal(self)->None:

        """
        Uniform sampling of the test signal.
        
        Generate a time domain signal
        """
        
        # generate a time axis: using Fs and N (nb_samples)
        self._time_axis = self._compute_time_axis()

        # generate signal
        self._sig_sampled = self._eval_signal(self._time_axis)

            
    def log_time(self)->None:
        
        
        
        # unit is a dictionary with keys = 1
        
        
        Ts = (1/self.fs)*self.time_scale
        
        print(f"1) -> Signal of Choice: {self.choice_signal}")
        print(f"\t - B = {self.bandwidth_Hz:g} Hz")
        print(f"\t - Fs = {self.fs:g} Hz | Ts = {Ts:.2f} {self.unit_time}")
        print(f"\t - Nb of samples = {self.nb_samples}")
        print(f"\t - Time window duration = {self._time_axis[-1] - self._time_axis[0]:.2f} s")
        print(f"\t\t -> start = {self._time_axis[0]:.2f} s |" 
              f"end = {self._time_axis[-1]:.2f} s" )
        
        print("==============================================================================================")
        
        

    def compute_spectrum(self)->None:
        
        # Checking if we have a time signal 1st
        if self._sig_sampled is None:
            raise RuntimeError("We don't have a time signal so we can apply fft \
                               and compute its specturm, Call generate_signal() \
                               before compute_spectrum()")

        # zero padding option -- MATLAB: 2^nextpow2(N)
        if self.zero_padd:
            self._length_fft = int(2 ** np.ceil(np.log2(self.nb_samples)))
        else:
            self._length_fft = self.nb_samples

        # MATLAB: fftshift(fft(x, Nfft)) -- np.fft.fft also pads with zeros at the end
        self._spectr = np.fft.fftshift(np.fft.fft(self._sig_sampled, self._length_fft))

        # frequency axis matching fftshift (correct for even AND odd Nfft)
        # for even Nfft this equals MATLAB's -fs/2 : fs/Nfft : fs/2 - fs/Nfft
        self._freq_step = self.fs / self._length_fft
        
        self._freq_bins = np.fft.fftshift(np.fft.fftfreq(self._length_fft, d=1/self.fs))
    
            
    def log_freq(self)->None:
        
        print("2) -> Spectrum Info:")
        print(f"\t - Zero Padding option is: {int(self.zero_padd)}")
        print(f"\t - Length fft (Nfft) = {self._length_fft}")
        print(f"\t - Frequency Step (Fs/Nfft)= {self._freq_step:.2f}")
        print("===============================================")

    def plot_time_signal(self):
        
        # check 1st if signal is generated correctly
        if self._sig_sampled is None:
            raise RuntimeError("We don't have a time signal to make the plot, \
                               call 'generate_signal()' 1st")
        
        self._set_plot_style() # setting Latex option

        over_sampling = 6
        
        # dense "continuous" version, returned but not stored
        time_cont = self._compute_time_axis(over_sampling)
        sig_analog = self._eval_signal(time_cont)
        
        ts = self.time_scale

        fig, ax = plt.subplots()
        
        ax.plot(time_cont * ts, sig_analog, "k", label="Continuous Time")
        ax.stem(self._time_axis * ts, self._sig_sampled, label="Sampled")

        # adjusting time zoom of time signal
        step_nb = 10 # how many step I want to see    
        
        limit = step_nb*(1/self.fs)*self.time_scale
        # this means I want to see step_nb of Ts adjusted to time_scale
        
        ax.set_xlim(-limit,limit)

        
        ax.grid(True)
        ax.set_title(r"Input Signal $x(t)$", fontsize=14)
        ax.set_xlabel(f"Time in [{self.unit_time}]", fontsize=14)
        ax.set_ylabel("Amplitude", fontsize=14)
        ax.tick_params(labelsize=12)
        ax.legend()
        
        fig.tight_layout()
        
        return fig, ax

    def plot_spectrum(self):
        
        if self._spectr is None:
            raise RuntimeError("spectrum is not yet computed, check your code")
        elif self._freq_bins is None:
            raise RuntimeError("freq axis is not yet generated, check your code")
            
        
        self._set_plot_style() # setting Latex option

        show_freq = self.fs / 2

        fig, ax = plt.subplots()
        
        ax.plot(self._freq_bins, np.abs(self._spectr)/self.fs)
        ax.set_xlim(-show_freq, show_freq)
        ax.grid(True)
        ax.set_title(r"Amplitude Spectrum of fft($x(t)$)", fontsize=14)
        ax.set_xlabel("Frequency [Hz]", fontsize=14)
        ax.tick_params(labelsize=14)
        
        fig.tight_layout()
        
        return fig, ax

    # ------------------------------------------------------------------
    # Private methods (MATLAB: methods (Access = private))
    # ------------------------------------------------------------------
    
    def _compute_time_axis(self, factor: int = 1) -> np.ndarray:
       
       """
       factor = 1: a uniform discrete (sampled) signal 
       
       factor > 1 (2,3,...): 
           - more points over the same time window.
           - used to mimic a continous time signal, and compare it with 
           the sampled signal (in a plot for example)
           
     factor should be integer, so N (nb of points) stays also an int
        
       - The time axis is a general one: it means we generate a negative time 
       also
       
           If a signal has a duration T, the time_axis will span
           from [-T/2; T/2[
       
       """
       # number of samples
       N = factor * self.nb_samples
       
       return np.arange(-N / 2, N / 2) / (factor * self.fs)
    
    
    def _eval_signal(self, t: np.ndarray) -> np.ndarray:
       
        """Analytical test signal evaluated on the time axis t.
        
        for this function, the signal taken are analytical signal
        that is signal having known formula, and known Fourier transform
        
        """
        
        # extracting bandwidth and other parameters so we can make formula more readable
        B = self.bandwidth_Hz
        amp = self.signal_amp

        # generating offset in function of B
        offset_freq = 0.5 * B
        offset_freq_2 = 0.25 * B

        
        if self.choice_signal == "sin":
            return amp * np.sin(2 * np.pi * B * t)
        
        if self.choice_signal == "sum_of_sinusoids_2":
            return (amp * np.sin(2 * np.pi * B * t)
                    + amp * np.sin(2 * np.pi * (B - offset_freq) * t))
        
        if self.choice_signal == "sum_of_sinusoids_3":
            return (amp * np.sin(2 * np.pi * B * t)
                    + amp * np.sin(2 * np.pi * (B - offset_freq) * t)
                    + amp * np.cos(2 * np.pi * (B - offset_freq - offset_freq_2) * t))
        
        if self.choice_signal == "sinc":
            # np.sinc(x) = sin(pi x)/(pi x), same normalized definition as MATLAB
            return 2 * B * np.sinc(2 * B * t)
        
        if self.choice_signal == "sinc_square":
            return B * np.sinc(B * t) ** 2
        
        if self.choice_signal == "periodic_rect":
            # MATLAB square(x, 50) -> scipy.signal.square(x, duty=0.5)
            return sps.square(2 * np.pi * B * t, duty=0.5)
            
        # if none of the above, 
        raise ValueError(f'Unknown signal "{self.choice_signal}"')
        
        
    @staticmethod
    def _missing_latex_tools() -> list:
        """Names of the tools needed by Matplotlib for LaTeX that are not installed."""
        
        missing = [prog for prog in ("latex", "dvipng") if shutil.which(prog) is None]

        # cm-super is a font package, not a program: ask LaTeX if it finds its file
        if shutil.which("kpsewhich"):
            found = subprocess.run(["kpsewhich", "type1ec.sty"], capture_output=True, text=True)
            if not found.stdout.strip():
                missing.append("cm-super")
        
        return missing

    def _set_plot_style(self):
        """Choose how the text of the figures is rendered.

        MATLAB: 'Interpreter','Latex' on each text. Matplotlib: set once in
        plt.rcParams, before creating the figure (it applies to all figures).
        """
        use_latex = self.use_latex

        if use_latex:
            missing = self._missing_latex_tools()
            if missing:
                warnings.warn(f"LaTeX rendering needs {', '.join(missing)}: "
                              "using the built-in LaTeX-like font instead")
                use_latex = False

        plt.rcParams.update({
            "text.usetex": use_latex,
            "font.family": "serif",
            # LaTeX uses its own Computer Modern; cmr10 is the copy shipped with Matplotlib
            "font.serif": "Computer Modern Roman" if use_latex else "cmr10",
            "mathtext.fontset": "cm",
            "axes.formatter.use_mathtext": True,   # cmr10 has no minus sign for the ticks
        })
        
        
        
        
        
        
        
        
