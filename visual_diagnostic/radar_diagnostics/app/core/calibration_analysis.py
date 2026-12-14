import numpy as np
from app.models.radar_frame import RadarFrame
from app.config import ThresholdSettings

class CalibrationAnalysis:
    """Handles the mathematical comparison requirements for Calibration Data."""

    @staticmethod
    def compare_psp_measurements(frame1: RadarFrame, frame2: RadarFrame, phase_mode: str = "degrees") -> dict:
        """
        Compare between PSP final measurements.
        Subtracts real measurement matrices and shows diffs for elements/frequencies.
        """
        if frame1 is None or frame2 is None:
            return {"summary": "Error: Missing frame(s) for PSP comparison.", "amp_diff": [], "phase_diff": []}

        # We assume frame1 is Baseline, frame2 is Target.
        # We diff the display matrices (which handles radians vs degrees unwrapping if it's phase).
        m1 = frame1.get_display_matrix(phase_mode=phase_mode)
        m2 = frame2.get_display_matrix(phase_mode=phase_mode)

        if m1.shape != m2.shape:
            return {"summary": "Error: Frame shape mismatch.", "amp_diff": [], "phase_diff": []}

        diff = m2 - m1
        return {
            "summary": f"Compared {frame1.num_elements} elements across {frame1.num_frequencies} frequencies.",
            "diff_matrix": diff,
            "max_diff": float(np.max(np.abs(diff))),
            "mean_diff": float(np.mean(np.abs(diff)))
        }
    
    @staticmethod
    def compare_validation_verification(amp_frame: RadarFrame, phase_frame: RadarFrame, noise_frame: RadarFrame, thresholds: ThresholdSettings) -> dict:
        """
        Compare between validation and verification results using actual Thresholds. 
        Calculates pass/fail across the elements.
        """
        res = {
            "amp": {"pass": 0, "fail": 0},
            "phase": {"pass": 0, "fail": 0},
            "snr": {"pass": 0, "fail": 0},
            "total_elements": 0
        }

        # Elements evaluated based on Amp Frame as primary
        if amp_frame is not None:
            res["total_elements"] = amp_frame.num_elements
            m = amp_frame.get_display_matrix()
            # Fails if any freq for an element is out of bounds
            out_of_bounds = (m < thresholds.amp_min_db) | (m > thresholds.amp_max_db)
            element_fails = np.any(out_of_bounds, axis=1)
            failed_count = int(np.sum(element_fails))
            res["amp"]["fail"] = failed_count
            res["amp"]["pass"] = amp_frame.num_elements - failed_count

        if phase_frame is not None:
            # For phase we typically look at deviation from a baseline or unwrapped linearity.
            # As a simple validation, we check if max deviation across freqs exceeds threshold.
            # Mean normalized deviation:
            m = phase_frame.get_display_matrix(phase_mode="degrees")
            m_mean = np.mean(m, axis=1, keepdims=True)
            dev = np.abs(m - m_mean)
            element_fails = np.any(dev > thresholds.phase_max_deviation_deg, axis=1)
            failed_count = int(np.sum(element_fails))
            res["phase"]["fail"] = failed_count
            res["phase"]["pass"] = phase_frame.num_elements - failed_count
            if res["total_elements"] == 0:
                res["total_elements"] = phase_frame.num_elements

        if noise_frame is not None:
            m = noise_frame.get_display_matrix()
            # Fails if noise is higher than acceptable max
            element_fails = np.any(m > thresholds.noise_max_db, axis=1)
            failed_count = int(np.sum(element_fails))
            res["snr"]["fail"] = failed_count
            res["snr"]["pass"] = noise_frame.num_elements - failed_count
            if res["total_elements"] == 0:
                res["total_elements"] = noise_frame.num_elements

        return res

    @staticmethod
    def compare_calibration_tables(table1: RadarFrame, table2: RadarFrame) -> dict:
        """
        Compare between calculated calibration tables from different running tests.
        """
        if table1 is None or table2 is None:
            return {"summary": "Error: Missing tables.", "is_failure": False}
            
        m1 = table1.matrix
        m2 = table2.matrix
        if m1.shape != m2.shape:
             return {"summary": "Error: Shape mismatch.", "is_failure": False}

        diff = m2 - m1
        max_dev = float(np.max(np.abs(diff)))
        mean_dev = float(np.mean(np.abs(diff)))
        
        return {
            "max_deviation": max_dev,
            "mean_deviation": mean_dev,
            "dimensions": f"{m1.shape[0]}x{m1.shape[1]}",
            "is_failure": max_dev > 10.0  # Use an arbitrary large delta for fail alert
        }
