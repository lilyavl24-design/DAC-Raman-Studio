import pyqtgraph as pg


class RamanPlotWidget(pg.PlotWidget):
    def __init__(self):
        super().__init__()

        self.setBackground("#111827")

        self.showGrid(x=True, y=True)

        self.setLabel("bottom", "Raman Shift (cm⁻¹)")
        self.setLabel("left", "Intensity (a.u.)")

        self.setTitle("DAC Raman Studio")

        # Demo plot
        self.plot(
            [100, 200, 300, 400, 500],
            [1, 3, 2, 5, 4],
            pen="#8BC5FF"
        )
