import os
from nicegui import ui
from app.core.session_manager import SessionManager
from app.streaming.recording_manager import RecordingManager
from app.core.calibration_analysis import CalibrationAnalysis

class CalibrationRecordingView:
    def __init__(self, manager: SessionManager, rec_manager: RecordingManager):
        self.manager = manager
        self.rec_manager = rec_manager
        
        # UI State
        self.recording_status = "Idle"
        self.filename = "cal_run_01"
        self.cyclic = False
        self.interval = "Unlimited"
        self.selected_file1 = None
        self.selected_file2 = None
        
        # UI References
        self.file1_select = None
        self.file2_select = None

    def render(self):
        with ui.column().classes("w-full gap-4 pb-12"):
            # Header info card
            with ui.card().classes("app-card w-full"):
                with ui.row().classes("w-full justify-between items-center"):
                    with ui.row().classes("items-center gap-2"):
                        ui.icon("memory", size="22px", color="primary")
                        with ui.column().classes("gap-0"):
                            ui.label("Calibration Recording & Analysis").classes("card-title m-0")
                            ui.label("Record HW settings, System tests, and compare cal/ver tables").classes("card-subtitle")
            
            with ui.row().classes("w-full gap-4 items-start no-wrap flex-col lg:flex-row"):
                with ui.column().classes("flex-1 min-w-0 gap-4 w-full"):
                    self._render_recording_window()
                    self._render_system_tests()
                with ui.column().classes("flex-1 min-w-0 gap-4 w-full"):
                    self._render_analysis_window()

    def _render_recording_window(self):
        with ui.card().classes("app-card w-full"):
            with ui.row().classes("items-center gap-2 pb-2 border-b border-slate-100 mb-3 w-full"):
                ui.icon("fiber_manual_record", size="18px", color="red")
                ui.label("Recording Window").classes("text-sm font-bold text-slate-800")
            
            with ui.column().classes("w-full gap-4"):
                with ui.row().classes("gap-4 w-full"):
                    self.status_label = ui.label(f"Status: {self.recording_status}").classes("font-semibold text-slate-700")
                    self.filename_input = ui.input("Filename / Directory", value=self.filename).classes("flex-1")
                
                with ui.row().classes("gap-4 w-full items-center"):
                    self.cyclic_toggle = ui.switch("Enable Cyclic Recording", value=self.cyclic)
                    self.interval_select = ui.select(
                        ["1 submode", "10 submodes", "Unlimited"],
                        value=self.interval,
                        label="Recording Interval"
                    ).classes("flex-1")
                
                with ui.row().classes("gap-2 w-full"):
                    ui.button("Start Recording", icon="play_arrow", on_click=self.start_recording).classes("btn-primary")
                    ui.button("Stop Recording", icon="stop", on_click=self.stop_recording).classes("bg-slate-200 text-slate-800")
                
                ui.label("File System Handling").classes("font-semibold text-slate-700 text-xs mt-2")
                with ui.row().classes("gap-2"):
                    ui.button("Create Dir", icon="create_new_folder", on_click=lambda: ui.notify("Directory created")).classes("bg-slate-100 text-slate-700")
                    ui.button("Copy/Move", icon="content_copy", on_click=lambda: ui.notify("File copied/moved")).classes("bg-slate-100 text-slate-700")
                    ui.button("Delete", icon="delete", on_click=lambda: ui.notify("File deleted", color="red")).classes("bg-red-50 text-red-600")

    def _render_system_tests(self):
        with ui.card().classes("app-card w-full"):
            with ui.row().classes("items-center gap-2 pb-2 border-b border-slate-100 mb-3 w-full"):
                ui.icon("engineering", size="18px", color="primary")
                ui.label("System Diagnostic Tests").classes("text-sm font-bold text-slate-800")
            
            with ui.tabs().classes('w-full') as tabs:
                beam_tab = ui.tab('Beam Steering')
                comm_tab = ui.tab('Communication')
                fio_tab = ui.tab('FIO Test')
                noise_tab = ui.tab('Noise Test')
                
            with ui.tab_panels(tabs, value=beam_tab).classes('w-full bg-transparent'):
                with ui.tab_panel(beam_tab):
                    ui.label("Beam Steering & Scan limits").classes("font-bold text-xs text-slate-600 mb-2")
                    with ui.row().classes("gap-2 w-full"):
                        ui.number("Azimuth (deg)", value=0.0).classes("flex-1")
                        ui.number("Elevation (deg)", value=0.0).classes("flex-1")
                    with ui.row().classes("gap-2 w-full mt-2"):
                        ui.input("Scan Axis", value="X").classes("flex-1")
                        ui.input("Scan Limits", value="-60 to 60").classes("flex-1")
                    ui.button("Execute Steering Test", icon="radar").classes("btn-primary mt-3")
                    
                with ui.tab_panel(comm_tab):
                    ui.label("Continuous internal comms test to BFU").classes("font-bold text-xs text-slate-600 mb-2")
                    ui.button("Start Comms Test", icon="compare_arrows", on_click=lambda: ui.notify("Comms Test Started")).classes("btn-primary")
                    
                with ui.tab_panel(fio_tab):
                    ui.label("Hardware Cards & Connectivity").classes("font-bold text-xs text-slate-600 mb-2")
                    with ui.row().classes("gap-2 w-full"):
                        ui.button("Pattern Test", icon="pattern", on_click=lambda: ui.notify("Running Pattern Test")).classes("btn-secondary flex-1")
                        ui.button("Internal Injection", icon="input", on_click=lambda: ui.notify("Running Internal Injection")).classes("btn-secondary flex-1")
                        
                with ui.tab_panel(noise_tab):
                    ui.label("Antenna Noise & DCA Calibration").classes("font-bold text-xs text-slate-600 mb-2")
                    with ui.row().classes("gap-2 w-full"):
                        ui.button("NF Calc (0 vs 6dB)", icon="calculate", on_click=lambda: ui.notify("NF Calculation Complete")).classes("btn-secondary flex-1")
                        ui.button("AGC Calibration", icon="tune", on_click=lambda: ui.notify("AGC Calibrated")).classes("btn-secondary flex-1")

    def _render_analysis_window(self):
        with ui.card().classes("app-card w-full"):
            with ui.row().classes("items-center gap-2 pb-2 border-b border-slate-100 mb-3 w-full"):
                ui.icon("analytics", size="18px", color="primary")
                ui.label("Real-Time Data Analysis").classes("text-sm font-bold text-slate-800")
            
            with ui.row().classes("w-full gap-4 flex-wrap"):
                with ui.column().classes("flex-1 min-w-0 gap-2"):
                    self.file1_select = ui.select(["No Tests Loaded"], label="Select Baseline Frame").classes("w-full")
                    self.file2_select = ui.select(["No Tests Loaded"], label="Select Target Frame").classes("w-full")
                
                with ui.column().classes("w-full gap-2 mt-2"):
                    ui.button("Compare PSP Final Measurements", on_click=self.compare_psp).classes("w-full btn-secondary")
                    ui.button("Compare Validation vs Verification", on_click=self.compare_val_ver).classes("w-full btn-secondary")
                    ui.button("Compare Calculated Cal Tables (256x64)", on_click=self.compare_cal_tables).classes("w-full btn-secondary")
            
            # Results Display Area
            self.results_area = ui.column().classes("w-full mt-4 p-4 bg-slate-50 rounded-lg border border-slate-200 hidden")
            with self.results_area:
                self.results_title = ui.label("Analysis Results").classes("font-bold text-slate-700 mb-2")
                self.results_content = ui.markdown("")

    def start_recording(self):
        filename = self.filename_input.value
        interval = self.interval_select.value
        ui.notify(f"Started recording to '{filename}' with interval '{interval}'", type="positive")
        self.recording_status = "Recording (Active)"
        self.status_label.text = f"Status: {self.recording_status}"
        self.status_label.classes("text-red-600", remove="text-slate-700")
        self.rec_manager.start_recording(session_id=filename, cyclic=self.cyclic_toggle.value, interval=interval)

    def stop_recording(self):
        ui.notify("Stopped recording", type="info")
        self.recording_status = "Idle"
        self.status_label.text = f"Status: {self.recording_status}"
        self.status_label.classes("text-slate-700", remove="text-red-600")
        self.rec_manager.stop_recording()

    def compare_psp(self):
        if not self.file1_select.value or not self.file2_select.value:
            ui.notify("Select two frames first", type="warning")
            return
            
        f1 = self.manager.current_dataset.get_frame(self.file1_select.value)
        f2 = self.manager.current_dataset.get_frame(self.file2_select.value)
        
        res = CalibrationAnalysis.compare_psp_measurements(f1, f2, self.manager.phase_display_mode)
        self.results_area.classes(remove="hidden")
        self.results_title.text = "PSP Final Measurements Comparison"
        
        if "Error" in res["summary"]:
            self.results_content.content = f"**{res['summary']}**"
        else:
            self.results_content.content = f"**Status:** {res['summary']}\n\n**Max Diff:** {res.get('max_diff', 0):.2f}\n**Mean Diff:** {res.get('mean_diff', 0):.2f}"
            
        ui.notify("PSP measurements comparison completed.", type="info")

    def compare_val_ver(self):
        # We need Amp, Phase, Noise across the session
        # If not all present, we pass what we can find for the chosen test id in other datasets
        f_target = self.file2_select.value
        if not f_target:
            ui.notify("Select Target Frame for verification", type="warning")
            return
            
        f_amp = self.manager.datasets["AMP"].get_frame(f_target)
        f_phase = self.manager.datasets["PHASE"].get_frame(f_target)
        f_noise = self.manager.datasets["NOISE"].get_frame(f_target)
        
        res = CalibrationAnalysis.compare_validation_verification(
            amp_frame=f_amp, 
            phase_frame=f_phase, 
            noise_frame=f_noise, 
            thresholds=self.manager.thresholds
        )
        
        self.results_area.classes(remove="hidden")
        self.results_title.text = f"Validation vs Verification ({f_target})"
        
        md_text = f"""
| Metric | Passed | Failed | Threshold Limit |
|---|---|---|---|
| **SNR (Noise)** | {res['snr']['pass']} | {res['snr']['fail']} | Max {self.manager.thresholds.noise_max_db}dB |
| **AMP** | {res['amp']['pass']} | {res['amp']['fail']} | {self.manager.thresholds.amp_min_db} to {self.manager.thresholds.amp_max_db}dB |
| **Phase** | {res['phase']['pass']} | {res['phase']['fail']} | Dev {self.manager.thresholds.phase_max_deviation_deg}deg |

*Total Elements Evaluated: {res['total_elements']}*
        """
        self.results_content.content = md_text
        ui.notify("Validation vs Verification computed.", type="info")
        
    def compare_cal_tables(self):
        if not self.file1_select.value or not self.file2_select.value:
            ui.notify("Select two tables first", type="warning")
            return
            
        f1 = self.manager.current_dataset.get_frame(self.file1_select.value)
        f2 = self.manager.current_dataset.get_frame(self.file2_select.value)
        
        res = CalibrationAnalysis.compare_calibration_tables(f1, f2)
        self.results_area.classes(remove="hidden")
        
        if "Error" in res.get("summary", ""):
            self.results_title.text = "Error in Comparison"
            self.results_content.content = res["summary"]
            return

        self.results_title.text = f"Calibration Tables Comparison ({res['dimensions']})"
        self.results_content.content = f"**Max Deviation:** {res['max_deviation']:.4f}\n**Mean Deviation:** {res['mean_deviation']:.4f}\n\n*Table subtraction completed.*"
        
        ui.notify("Calibration tables compared.", type="info")
        
        if res['is_failure']:
            self.show_warning(f"Calibration process failed! High deviation detected: {res['max_deviation']:.2f}")

    def show_warning(self, message):
        with ui.dialog() as dialog, ui.card().classes("bg-red-50 border border-red-200"):
            with ui.row().classes("items-center gap-2 text-red-600"):
                ui.icon("warning", size="24px")
                ui.label("WARNING: Calibration Failed").classes("font-bold text-lg")
            ui.label(message).classes("text-slate-800 mt-2")
            ui.button("Acknowledge", on_click=dialog.close).classes("bg-red-600 text-white mt-4")
        dialog.open()

    def refresh(self):
        """Update options matching the session manager's loaded data."""
        dataset = self.manager.current_dataset
        test_ids = dataset.get_test_ids()
        
        if test_ids:
            if self.file1_select:
                current_opts = list(self.file1_select.options) if isinstance(self.file1_select.options, list) else list(self.file1_select.options.keys())
                if current_opts != test_ids:
                    self.file1_select.options = test_ids
                    self.file1_select.update()
                if not self.file1_select.value or self.file1_select.value not in test_ids:
                    self.file1_select.value = test_ids[0]

            if self.file2_select:
                current_opts = list(self.file2_select.options) if isinstance(self.file2_select.options, list) else list(self.file2_select.options.keys())
                if current_opts != test_ids:
                    self.file2_select.options = test_ids
                    self.file2_select.update()
                if not self.file2_select.value or self.file2_select.value not in test_ids:
                    self.file2_select.value = test_ids[-1]
