MUSE-EEG
========

MUSE-EEG tools

## Real-Time EEG Visualization

This script provides a real-time visualization of EEG frequency bands (Delta, Theta, Alpha, Beta, Gamma) from a MUSE headband.

### Setup

1.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Connect to MUSE Headband:**
    - Make sure your MUSE headband is paired with your computer.
    - Find your MUSE's Bluetooth address.
    - Start the EEG stream from the command line using `muselsl`:
      ```bash
      muselsl stream --address <Your-MUSE-Address>
      ```

### Running the Visualization

Once the LSL stream is running, execute the `eeg_visualization.py` script:

```bash
python eeg_visualization.py
```

A window will open displaying the real-time EEG frequency band data.
