import numpy as np
from muselsl import stream, list_muses
from scipy.signal import welch
import pyqtgraph as pg
from pyqtgraph.Qt import QtCore, QtGui
from pylsl import StreamInlet, resolve_byprop

# EEG band definitions
BANDS = {
    "Delta": (0.5, 4),
    "Theta": (4, 8),
    "Alpha": (8, 12),
    "Beta": (12, 30),
    "Gamma": (30, 100),
}
SAMPLING_FREQUENCY = 256  # MUSE sampling frequency
EPOCH_LENGTH = 1  # 1 second epochs
BUFFER_LENGTH = SAMPLING_FREQUENCY * EPOCH_LENGTH
ELECTRODES = ['TP9', 'AF7', 'AF8', 'TP10'] # Muse 2016 electrodes

class RealTimeVisualizer:
    def __init__(self):
        self.app = QtGui.QApplication([])
        self.win = pg.GraphicsWindow(title="EEG Frequency Bands")
        self.plots = {}
        self.bars = {}

        for i, electrode in enumerate(ELECTRODES):
            plot = self.win.addPlot(title=electrode, row=i, col=0)
            self.plots[electrode] = plot
            x = np.arange(len(BANDS))
            y = np.zeros(len(BANDS))
            self.bars[electrode] = pg.BarGraphItem(x=x, height=y, width=0.6, brushes=['r', 'g', 'b', 'c', 'm'])
            plot.addItem(self.bars[electrode])
            plot.getAxis('bottom').setTicks([list(zip(range(len(BANDS)), BANDS.keys()))])

        print("Looking for an EEG stream...")
        streams = resolve_byprop('type', 'EEG', timeout=2)
        if len(streams) == 0:
            raise RuntimeError("Can't find EEG stream.")
        print("Started acquiring data.")
        self.inlet = StreamInlet(streams[0], max_chunklen=BUFFER_LENGTH)
        self.eeg_buffer = np.zeros((BUFFER_LENGTH, len(ELECTRODES)))

    def update(self):
        samples, _ = self.inlet.pull_chunk(timeout=1.0, max_samples=BUFFER_LENGTH)
        if samples:
            samples = np.array(samples)
            self.eeg_buffer = np.concatenate((self.eeg_buffer[samples.shape[0]:, :], samples), axis=0)

            for i, electrode in enumerate(ELECTRODES):
                band_powers = []
                for band in BANDS.values():
                    power = self.get_band_power(self.eeg_buffer[:, i], band)
                    band_powers.append(power)
                self.bars[electrode].setOpts(height=band_powers)

    def get_band_power(self, eeg_data, band, sf=SAMPLING_FREQUENCY):
        nyquist_freq = sf / 2.
        low, high = band
        freqs, psd = welch(eeg_data, sf)
        freq_res = freqs[1] - freqs[0]
        band_psd = psd[(freqs >= low) & (freqs < high)]
        return np.sum(band_psd) * freq_res

    def start(self):
        timer = QtCore.QTimer()
        timer.timeout.connect(self.update)
        timer.start(50)  # Update every 50ms
        self.app.exec_()

def main():
    muses = list_muses()
    if not muses:
        print("No MUSE devices found.")
        return

    # Do not autostart the stream, the visualizer will connect to the LSL stream
    # stream(muses[0]['address'])

    # To run this, you need to first start the stream from the muse-lsl command line
    # muselsl stream --address <Your-MUSE-Address>
    # Then run this script.

    vis = RealTimeVisualizer()
    vis.start()

if __name__ == "__main__":
    main()
