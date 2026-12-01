import pyqtgraph as pg

class RamanPlotWidget(pg.PlotWidget):
    def __init__(self):
        super().__init__()

        self.setBackground("#111827")

        self.setTitle("DAC Raman Studio")

        self.showGrid(x=True, y=True)
