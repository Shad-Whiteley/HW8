#region imports
import numpy as np
import PyQt5.QtWidgets as qtw

# importing from previous work on least squares fit
from LeastSquares import LeastSquaresFit_Class
#endregion

#region class definitions
class Pump_Model():
    """
    This is the pump model.  It just stores data.
    """
    def __init__(self):  # pump class constructor
        # create some class variables for storing information
        self.PumpName = ""
        self.FlowUnits = ""
        self.HeadUnits = ""

        # place to store data from file
        self.FlowData = np.array([])
        self.HeadData = np.array([])
        self.EffData = np.array([])

        # place to store coefficients for polynomial fits
        self.HeadCoefficients = np.array([])
        self.EfficiencyCoefficients = np.array([])

        # create two instances (objects) of least squares class
        self.LSFitHead = LeastSquaresFit_Class()
        self.LSFitEff = LeastSquaresFit_Class()


class Pump_Controller():
    def __init__(self):
        self.Model = Pump_Model()
        self.View = Pump_View()

    #region functions to modify data of the model
    def ImportFromFile(self, data):
        """
        This processes the list of strings in data to build the pump model
        :param data:
        :return:
        """
        self.Model.PumpName = data[0].strip()

        # data[1] is the header labels line
        # data[2] is the units line
        L = data[2].split()
        self.Model.FlowUnits = L[0].strip()
        self.Model.HeadUnits = L[1].strip()

        # extracts flow, head and efficiency data and calculates coefficients
        self.SetData(data[3:])
        self.updateView()

    def SetData(self, data):
        '''
        Expects three columns of data in an array of strings with space delimiter
        Parse line and build arrays.
        :param data:
        :return:
        '''
        # erase existing data
        self.Model.FlowData = np.array([])
        self.Model.HeadData = np.array([])
        self.Model.EffData = np.array([])

        # parse new data
        for L in data:
            if not L.strip():
                continue
            Cells = L.split()  # parse the line into an array of strings
            self.Model.FlowData = np.append(self.Model.FlowData, float(Cells[0].strip()))
            self.Model.HeadData = np.append(self.Model.HeadData, float(Cells[1].strip()))
            self.Model.EffData = np.append(self.Model.EffData, float(Cells[2].strip()))

        # call least square fit for head and efficiency
        self.LSFit()

    def LSFit(self):
        """
        Fit the data:
        - Head: cubic fit
        - Efficiency: cubic fit
        """
        self.Model.LSFitHead.x = self.Model.FlowData
        self.Model.LSFitHead.y = self.Model.HeadData
        self.Model.HeadCoefficients = self.Model.LSFitHead.LeastSquares(2)

        self.Model.LSFitEff.x = self.Model.FlowData
        self.Model.LSFitEff.y = self.Model.EffData
        self.Model.EfficiencyCoefficients = self.Model.LSFitEff.LeastSquares(3)
    #endregion

    #region functions interacting with view
    def setViewWidgets(self, w):
        self.View.setViewWidgets(w)

    def updateView(self):
        self.View.updateView(self.Model)
    #endregion


class Pump_View():
    def __init__(self):
        """
        In this constructor, I create some QWidgets as placeholders until they get defined later.
        """
        self.LE_PumpName = qtw.QLineEdit()
        self.LE_FlowUnits = qtw.QLineEdit()
        self.LE_HeadUnits = qtw.QLineEdit()
        self.LE_HeadCoefs = qtw.QLineEdit()
        self.LE_EffCoefs = qtw.QLineEdit()
        self.ax = None
        self.canvas = None

    def updateView(self, Model):
        """
        Put model parameters in the widgets.
        :param Model:
        :return:
        """
        self.LE_PumpName.setText(Model.PumpName)
        self.LE_FlowUnits.setText(Model.FlowUnits)
        self.LE_HeadUnits.setText(Model.HeadUnits)
        self.LE_HeadCoefs.setText(Model.LSFitHead.GetCoeffsString())
        self.LE_EffCoefs.setText(Model.LSFitEff.GetCoeffsString())
        self.DoPlot(Model)

    def DoPlot(self, Model):
        """
        Create the plot.
        :param Model:
        :return:
        """
        headx, heady, headRSq = Model.LSFitHead.GetPlotInfo(3, npoints=500)
        effx, effy, effRSq = Model.LSFitEff.GetPlotInfo(3, npoints=500)

        axes = self.ax
        axes.clear()

        # left axis: head
        head_line, = axes.plot(
            headx, heady, 'k--',
            label=f'Head($R^2$ = {headRSq:0.3f})'
        )
        head_pts = axes.plot(
            Model.FlowData, Model.HeadData,
            'ko', markerfacecolor='white',
            label='Head'
        )[0]

        axes.set_xlabel(f'Flow Rate ({Model.FlowUnits})')
        axes.set_ylabel(f'Head ({Model.HeadUnits})')
        axes.set_title('Pump Head and Efficiency Curves')

        # right axis: efficiency
        ax2 = axes.twinx()
        eff_line, = ax2.plot(
            effx, effy, 'k:',
            label=f'Efficiency($R^2$ = {effRSq:0.3f})'
        )
        eff_pts = ax2.plot(
            Model.FlowData, Model.EffData,
            '^', color='k', markerfacecolor='white',
            linestyle='None',
            label='Efficiency'
        )[0]
        ax2.set_ylabel('Efficiency (%)')

        # legends
        axes.legend(handles=[head_line, head_pts], loc='lower left')
        ax2.legend(handles=[eff_line, eff_pts], loc='upper right')

        axes.grid(False)
        self.canvas.draw()

    def setViewWidgets(self, w):
        self.LE_PumpName, self.LE_FlowUnits, self.LE_HeadUnits, self.LE_HeadCoefs, self.LE_EffCoefs, self.ax, self.canvas = w
#endregion