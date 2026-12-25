"""

The script will simulate FFT for several paramters:
    B, Fs and N

run: python main_sim_spectrum_oop.py

All parameters are grouped in the SpectrumSim object (python_scripts/spectrum_sim.py).

Signal choices: SpectrumSim.SIGNAL_LIST
(sin, sum_of_sinusoids_2, sum_of_sinusoids_3, sinc, sinc_square, periodic_rect)

    For now , I consider analytical signals

"""

import matplotlib.pyplot as plt

from python_scripts.spectrum_sim import SpectrumSim


def main():
    
    plt.close("all")  # MATLAB: close all

#  SIGNAL_LIST: ClassVar[tuple] = ("sin", "sum_of_sinusoids_2", "sum_of_sinusoids_3",
#                                 "sinc", "sinc_square", "periodic_rect")

    sim = SpectrumSim(
        choice_signal="sinc_square",
        bandwidth_Hz=30,
        nb_samples=400,
        oversampling_factor=3,   # Fs = oversampling_factor*B with oversampling_factor > 2
        signal_amp=1,
        zero_padd=True,
        time_scale=1e3, # 1 -> s, 1e3 -> ms
        logging=True,
        use_latex=True
    )
    
    

    sim.run()
    
    plt.show() # Python needs this to show figures


if __name__ == "__main__":
    main()
