# Builds excel/Traffic_Analysis_Excel.xlsx (called by 05_export_reports.py).
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.chart import BarChart, LineChart, PieChart, Reference



# Build the Excel report from the cleaned CSV.
# Summary sheets use COUNTIF / SUMIF / AVERAGEIF formulas on the Data sheet,
# so they update automatically if the data changes.
def build_workbook(src, dest):
    df = pd.read_csv(src)
    df['Date'] = pd.to_datetime(df['Date'], format='%Y-%m-%d')
    df['Time'] = pd.to_datetime(df['Time'], format='%H:%M').dt.time
    N = len(df); LAST = N + 1

    F = 'Arial'
    hdr_font = Font(name=F, bold=True, color='FFFFFF'); hdr_fill = PatternFill('solid', fgColor='1F4E78')
    body = Font(name=F); bold = Font(name=F, bold=True)
    title_font = Font(name=F, bold=True, size=16, color='1F4E78')
    thin = Side(style='thin', color='BFBFBF'); box = Border(left=thin, right=thin, top=thin, bottom=thin)
    tot_fill = PatternFill('solid', fgColor='DDEBF7')
    calc_fill = PatternFill('solid', fgColor='E2EFDA')

    wb = Workbook()
    ws_dash = wb.active; ws_dash.title = 'Dashboard'
    ws_find = wb.create_sheet('Findings')

    data_cols = ['Violation_ID','Violation_Type','Fine_Amount','Location','Date','Time','Vehicle_Type','Driver_Age','Driver_Gender','License_Type','Penalty_Points','Weather_Condition','Road_Condition','Issuing_Agency','Helmet_Worn','Seatbelt_Worn','Speed_Limit','Recorded_Speed','Alcohol_Level','Breathalyzer_Result','Fine_Paid','Payment_Method','Previous_Violations','Is_Future_Dated','Payment_Status_Consistent','Breathalyzer_Consistent','Vehicle_Model_Year_Valid','Driver_Age_Valid','Data_Quality_Issue_Count','Needs_Data_Quality_Review']
    col = {n: L(i+1) for i, n in enumerate(data_cols)}
    calc_cols = ['Hour','Time_Period','Age_Group','Speed_Diff','Over_Speeding','Repeat_Offender','Year']
    for i, n in enumerate(calc_cols):
        col[n] = L(len(data_cols)+i+1)

    def R(name):
        return f"Data!${col[name]}$2:${col[name]}${LAST}"

    def header(ws, row, labels, start=1):
        for j, t in enumerate(labels):
            c = ws.cell(row=row, column=start+j, value=t)
            c.font = hdr_font; c.fill = hdr_fill; c.border = box
            c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

    def style_range(ws, r1, r2, c1, c2, fmts=None):
        for r in range(r1, r2+1):
            for c in range(c1, c2+1):
                cell = ws.cell(row=r, column=c); cell.font = body; cell.border = box
                if fmts and c in fmts: cell.number_format = fmts[c]

    def widths(ws, w):
        for k, v in w.items(): ws.column_dimensions[k].width = v

    def title(ws, text, sub=None):
        ws['A1'] = text; ws['A1'].font = title_font
        if sub:
            ws['A2'] = sub; ws['A2'].font = Font(name=F, italic=True, color='595959')

    # Sheet: violations by type (cases, share, average / total / unpaid fines)
    ws = wb.create_sheet('By_Violation')
    title(ws, 'Violations by Type', 'All values are live formulas on the Data sheet')
    types = df['Violation_Type'].value_counts().index.tolist()
    header(ws, 4, ['Violation Type','Cases','Share %','Avg Fine (Rs)','Total Fine (Rs)','Unpaid Fine (Rs)','Unpaid %'])
    for i, t in enumerate(types):
        r = 5 + i
        ws.cell(r,1,t)
        ws.cell(r,2,f'=COUNTIF({R("Violation_Type")},A{r})')
        ws.cell(r,3,f'=B{r}/B${5+len(types)}')
        ws.cell(r,4,f'=AVERAGEIF({R("Violation_Type")},A{r},{R("Fine_Amount")})')
        ws.cell(r,5,f'=SUMIF({R("Violation_Type")},A{r},{R("Fine_Amount")})')
        ws.cell(r,6,f'=SUMIFS({R("Fine_Amount")},{R("Violation_Type")},A{r},{R("Fine_Paid")},"No")')
        ws.cell(r,7,f'=F{r}/E{r}')
    tr = 5 + len(types)
    ws.cell(tr,1,'Total'); ws.cell(tr,2,f'=SUM(B5:B{tr-1})'); ws.cell(tr,3,f'=SUM(C5:C{tr-1})')
    ws.cell(tr,4,f'=E{tr}/B{tr}'); ws.cell(tr,5,f'=SUM(E5:E{tr-1})'); ws.cell(tr,6,f'=SUM(F5:F{tr-1})'); ws.cell(tr,7,f'=F{tr}/E{tr}')
    style_range(ws, 5, tr, 1, 7, {2:'#,##0',3:'0.0%',4:'#,##0',5:'#,##0',6:'#,##0',7:'0.0%'})
    for c in range(1,8): ws.cell(tr,c).font = bold; ws.cell(tr,c).fill = tot_fill
    widths(ws, {'A':26,'B':12,'C':12,'D':16,'E':18,'F':18,'G':12})
    VT_LAST = tr - 1
    ch = BarChart(); ch.type = 'bar'; ch.title = 'Violations by Type'; ch.style = 10
    ch.add_data(Reference(ws, min_col=2, min_row=4, max_row=VT_LAST), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=VT_LAST))
    ch.legend = None; ch.roundedCorners = False; ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.y_axis.title = 'Cases'; ch.height = 9; ch.width = 18
    ws.add_chart(ch, 'I4')
    ch2 = BarChart(); ch2.type = 'col'; ch2.title = 'Average Fine by Violation Type (Rs)'; ch2.style = 10
    ch2.add_data(Reference(ws, min_col=4, min_row=4, max_row=VT_LAST), titles_from_data=True)
    ch2.set_categories(Reference(ws, min_col=1, min_row=5, max_row=VT_LAST))
    ch2.legend = None; ch2.roundedCorners = False; ch2.x_axis.delete = False; ch2.y_axis.delete = False
    ch2.height = 9; ch2.width = 18
    ws.add_chart(ch2, 'I23')
    ws_vt = ws

    # Sheet: violations by state
    ws = wb.create_sheet('By_Location')
    title(ws, 'Violations by Location (State)')
    locs = df['Location'].value_counts().index.tolist()
    header(ws, 4, ['Location','Cases','Share %','Avg Fine (Rs)','Over-speeding %'])
    for i, t in enumerate(locs):
        r = 5 + i
        ws.cell(r,1,t); ws.cell(r,2,f'=COUNTIF({R("Location")},A{r})')
        ws.cell(r,3,f'=B{r}/B${5+len(locs)}')
        ws.cell(r,4,f'=AVERAGEIF({R("Location")},A{r},{R("Fine_Amount")})')
        ws.cell(r,5,f'=SUMIF({R("Location")},A{r},{R("Over_Speeding")})/B{r}')
    tr = 5 + len(locs)
    ws.cell(tr,1,'Total'); ws.cell(tr,2,f'=SUM(B5:B{tr-1})'); ws.cell(tr,3,f'=SUM(C5:C{tr-1})')
    ws.cell(tr,4,f'=AVERAGE({R("Fine_Amount")})'); ws.cell(tr,5,f'=SUM({R("Over_Speeding")})/B{tr}')
    style_range(ws, 5, tr, 1, 5, {2:'#,##0',3:'0.0%',4:'#,##0',5:'0.0%'})
    for c in range(1,6): ws.cell(tr,c).font = bold; ws.cell(tr,c).fill = tot_fill
    widths(ws, {'A':22,'B':12,'C':12,'D':16,'E':16})
    ch = BarChart(); ch.type = 'bar'; ch.title = 'Violations by Location'; ch.style = 10
    ch.add_data(Reference(ws, min_col=2, min_row=4, max_row=tr-1), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=tr-1))
    ch.legend = None; ch.roundedCorners = False; ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.height = 12; ch.width = 18
    ws.add_chart(ch, 'G4')

    # Sheet: violations by vehicle type
    ws = wb.create_sheet('By_Vehicle')
    title(ws, 'Violations by Vehicle Type')
    veh = df['Vehicle_Type'].value_counts().index.tolist()
    header(ws, 4, ['Vehicle Type','Cases','Share %','Avg Fine (Rs)','Avg Speed Diff (km/h)','Avg Driver Age'])
    for i, t in enumerate(veh):
        r = 5 + i
        ws.cell(r,1,t); ws.cell(r,2,f'=COUNTIF({R("Vehicle_Type")},A{r})')
        ws.cell(r,3,f'=B{r}/B${5+len(veh)}')
        ws.cell(r,4,f'=AVERAGEIF({R("Vehicle_Type")},A{r},{R("Fine_Amount")})')
        ws.cell(r,5,f'=AVERAGEIF({R("Vehicle_Type")},A{r},{R("Speed_Diff")})')
        ws.cell(r,6,f'=AVERAGEIF({R("Vehicle_Type")},A{r},{R("Driver_Age")})')
    tr = 5 + len(veh)
    ws.cell(tr,1,'Total'); ws.cell(tr,2,f'=SUM(B5:B{tr-1})'); ws.cell(tr,3,f'=SUM(C5:C{tr-1})')
    ws.cell(tr,4,f'=AVERAGE({R("Fine_Amount")})'); ws.cell(tr,5,f'=AVERAGE({R("Speed_Diff")})'); ws.cell(tr,6,f'=AVERAGE({R("Driver_Age")})')
    style_range(ws, 5, tr, 1, 6, {2:'#,##0',3:'0.0%',4:'#,##0',5:'0.0',6:'0.0'})
    for c in range(1,7): ws.cell(tr,c).font = bold; ws.cell(tr,c).fill = tot_fill
    widths(ws, {'A':20,'B':12,'C':12,'D':16,'E':22,'F':16})
    VEH_LAST = tr - 1
    ch = BarChart(); ch.type = 'col'; ch.title = 'Violations by Vehicle Type'; ch.style = 10
    ch.add_data(Reference(ws, min_col=2, min_row=4, max_row=VEH_LAST), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=VEH_LAST))
    ch.legend = None; ch.roundedCorners = False; ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.height = 9; ch.width = 16
    ws.add_chart(ch, 'H4')
    ws_veh = ws

    # Sheet: violations by hour, with peak / quietest hour
    ws = wb.create_sheet('By_Hour')
    title(ws, 'Violations by Hour of Day')
    header(ws, 4, ['Hour','Cases','Day / Night','Avg Fine (Rs)'])
    for h in range(24):
        r = 5 + h
        ws.cell(r,1,h); ws.cell(r,2,f'=COUNTIF({R("Hour")},A{r})')
        ws.cell(r,3,f'=IF(AND(A{r}>=6,A{r}<=17),"Day","Night")')
        ws.cell(r,4,f'=AVERAGEIF({R("Hour")},A{r},{R("Fine_Amount")})')
    ws.cell(30,1,'Total'); ws.cell(30,2,'=SUM(B5:B28)')
    ws.cell(30,4,f'=AVERAGE({R("Fine_Amount")})')
    style_range(ws, 5, 28, 1, 4, {2:'#,##0',4:'#,##0'}); style_range(ws, 30, 30, 1, 4, {2:'#,##0',4:'#,##0'})
    for c in range(1,5): ws.cell(30,c).font = bold; ws.cell(30,c).fill = tot_fill
    ws['F4'] = 'Day (06:00-17:59)'; ws['G4'] = '=SUMIF(C5:C28,"Day",B5:B28)'
    ws['F5'] = 'Night'; ws['G5'] = '=SUMIF(C5:C28,"Night",B5:B28)'
    ws['F6'] = 'Peak hour'; ws['G6'] = '=INDEX(A5:A28,MATCH(MAX(B5:B28),B5:B28,0))'
    ws['F7'] = 'Quietest hour'; ws['G7'] = '=INDEX(A5:A28,MATCH(MIN(B5:B28),B5:B28,0))'
    for r in range(4,8):
        ws.cell(r,6).font = bold; ws.cell(r,7).font = body; ws.cell(r,7).number_format = '#,##0'
    widths(ws, {'A':10,'B':12,'C':14,'D':16,'F':20,'G':12})
    ch = LineChart(); ch.title = 'Violations by Hour'; ch.style = 12
    ch.add_data(Reference(ws, min_col=2, min_row=4, max_row=28), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=28))
    ch.legend = None; ch.roundedCorners = False; ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.x_axis.title = 'Hour'; ch.y_axis.title = 'Cases'; ch.height = 9; ch.width = 18
    ws.add_chart(ch, 'F10')
    ws_hour = ws

    # Sheet: age group x gender
    ws = wb.create_sheet('By_Age_Gender')
    title(ws, 'Age Group and Gender')
    ages = ['18-25','26-35','36-45','46-60','60+']; genders = sorted(df['Driver_Gender'].unique())
    header(ws, 4, ['Age Group'] + genders + ['Total','Repeat Offender %','Avg Fine (Rs)'])
    for i, a in enumerate(ages):
        r = 5 + i
        ws.cell(r,1,a)
        for j, g in enumerate(genders):
            ws.cell(r,2+j,f'=COUNTIFS({R("Age_Group")},$A{r},{R("Driver_Gender")},{L(2+j)}$4)')
        tc = 2 + len(genders)
        ws.cell(r,tc,f'=SUM(B{r}:{L(tc-1)}{r})')
        ws.cell(r,tc+1,f'=SUMIF({R("Age_Group")},A{r},{R("Repeat_Offender")})/{L(tc)}{r}')
        ws.cell(r,tc+2,f'=AVERAGEIF({R("Age_Group")},A{r},{R("Fine_Amount")})')
    tr = 5 + len(ages); tc = 2 + len(genders)
    ws.cell(tr,1,'Total')
    for j in range(len(genders)+1):
        ws.cell(tr,2+j,f'=SUM({L(2+j)}5:{L(2+j)}{tr-1})')
    ws.cell(tr,tc+1,f'=SUM({R("Repeat_Offender")})/{L(tc)}{tr}')
    ws.cell(tr,tc+2,f'=AVERAGE({R("Fine_Amount")})')
    fm = {c:'#,##0' for c in range(2,tc+1)}; fm[tc+1] = '0.0%'; fm[tc+2] = '#,##0'
    style_range(ws, 5, tr, 1, tc+2, fm)
    for c in range(1,tc+3): ws.cell(tr,c).font = bold; ws.cell(tr,c).fill = tot_fill
    ws.cell(tr+2,1,'Note: age bands have different widths (7, 10, 10, 15 and 16 years), so counts differ by band size.').font = Font(name=F, italic=True, color='595959')
    widths(ws, {'A':14,'B':12,'C':12,'D':12,'E':12,'F':18,'G':16})
    ch = BarChart(); ch.type = 'col'; ch.title = 'Violations by Age Group'; ch.style = 10
    ch.add_data(Reference(ws, min_col=tc, min_row=4, max_row=tr-1), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=tr-1))
    ch.legend = None; ch.roundedCorners = False; ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.height = 9; ch.width = 16
    ws.add_chart(ch, 'A15')
    ws_age = ws

    # Sheet: fine payment status, agencies and payment methods
    ws = wb.create_sheet('By_Payment')
    title(ws, 'Fine Payment Analysis')
    header(ws, 4, ['Fine Paid','Cases','Share %','Total Fine (Rs)'])
    for i, t in enumerate(['Yes','No']):
        r = 5 + i
        ws.cell(r,1,t); ws.cell(r,2,f'=COUNTIF({R("Fine_Paid")},A{r})'); ws.cell(r,3,f'=B{r}/B$7')
        ws.cell(r,4,f'=SUMIF({R("Fine_Paid")},A{r},{R("Fine_Amount")})')
    ws.cell(7,1,'Total'); ws.cell(7,2,'=SUM(B5:B6)'); ws.cell(7,3,'=SUM(C5:C6)'); ws.cell(7,4,'=SUM(D5:D6)')
    style_range(ws, 5, 7, 1, 4, {2:'#,##0',3:'0.0%',4:'#,##0'})
    for c in range(1,5): ws.cell(7,c).font = bold; ws.cell(7,c).fill = tot_fill
    header(ws, 10, ['Issuing Agency','Cases','Paid %','Avg Fine (Rs)'])
    ags = df['Issuing_Agency'].value_counts().index.tolist()
    for i, t in enumerate(ags):
        r = 11 + i
        ws.cell(r,1,t); ws.cell(r,2,f'=COUNTIF({R("Issuing_Agency")},A{r})')
        ws.cell(r,3,f'=COUNTIFS({R("Issuing_Agency")},A{r},{R("Fine_Paid")},"Yes")/B{r}')
        ws.cell(r,4,f'=AVERAGEIF({R("Issuing_Agency")},A{r},{R("Fine_Amount")})')
    style_range(ws, 11, 10+len(ags), 1, 4, {2:'#,##0',3:'0.0%',4:'#,##0'})
    r0 = 12 + len(ags)
    header(ws, r0, ['Payment Method','Cases','Share %','Avg Fine (Rs)'])
    pms = df['Payment_Method'].value_counts().index.tolist()
    for i, t in enumerate(pms):
        r = r0 + 1 + i
        ws.cell(r,1,t); ws.cell(r,2,f'=COUNTIF({R("Payment_Method")},A{r})'); ws.cell(r,3,f'=B{r}/B$7')
        ws.cell(r,4,f'=AVERAGEIF({R("Payment_Method")},A{r},{R("Fine_Amount")})')
    style_range(ws, r0+1, r0+len(pms), 1, 4, {2:'#,##0',3:'0.0%',4:'#,##0'})
    r1 = r0 + len(pms) + 2
    ws.cell(r1,1,'Data check: Fine_Paid = Yes but Payment_Method = Not Paid').font = bold
    ws.cell(r1,4,f'=COUNTIFS({R("Fine_Paid")},"Yes",{R("Payment_Method")},"Not Paid")').font = body
    ws.cell(r1,4).number_format = '#,##0'
    widths(ws, {'A':24,'B':12,'C':12,'D':18})
    pie = PieChart(); pie.title = 'Fines Paid vs Not Paid'
    pie.add_data(Reference(ws, min_col=2, min_row=4, max_row=6), titles_from_data=True)
    pie.set_categories(Reference(ws, min_col=1, min_row=5, max_row=6))
    pie.roundedCorners = False; pie.height = 8; pie.width = 12
    ws.add_chart(pie, 'F4')
    ws_pay = ws

    # Sheet: weather condition x violation type (heat-map colours)
    ws = wb.create_sheet('Weather_x_Violation')
    title(ws, 'Weather Condition by Violation Type (cases)')
    weathers = sorted(df['Weather_Condition'].unique())
    header(ws, 4, ['Weather'] + types + ['Total'])
    for i, w in enumerate(weathers):
        r = 5 + i
        ws.cell(r,1,w)
        for j in range(len(types)):
            ws.cell(r,2+j,f'=COUNTIFS({R("Weather_Condition")},$A{r},{R("Violation_Type")},{L(2+j)}$4)')
        ws.cell(r,2+len(types),f'=SUM(B{r}:{L(1+len(types))}{r})')
    tr = 5 + len(weathers)
    ws.cell(tr,1,'Total')
    for j in range(len(types)+1):
        ws.cell(tr,2+j,f'=SUM({L(2+j)}5:{L(2+j)}{tr-1})')
    style_range(ws, 5, tr, 1, 2+len(types), {c:'#,##0' for c in range(2,3+len(types))})
    for c in range(1,3+len(types)): ws.cell(tr,c).font = bold; ws.cell(tr,c).fill = tot_fill
    ws.column_dimensions['A'].width = 16
    for j in range(len(types)+1): ws.column_dimensions[L(2+j)].width = 14
    ws.row_dimensions[4].height = 32
    from openpyxl.formatting.rule import ColorScaleRule
    ws.conditional_formatting.add(f'B5:{L(1+len(types))}{tr-1}', ColorScaleRule(start_type='min', start_color='FFFFFF', end_type='max', end_color='F8696B'))

    # Sheet: speed bands (blue cells are editable inputs)
    ws = wb.create_sheet('Speeding')
    title(ws, 'Speed Analysis (Recorded Speed minus Speed Limit)')
    header(ws, 4, ['Speed Band','From (km/h over)','To (km/h over)','Cases','Share %','Avg Fine (Rs)'])
    bands = [('Within limit',-1000,0),('1-20 over',1,20),('21-40 over',21,40),('41+ over',41,1000)]
    for i, (n, lo, hi) in enumerate(bands):
        r = 5 + i
        ws.cell(r,1,n); ws.cell(r,2,lo); ws.cell(r,3,hi)
        ws.cell(r,2).font = Font(name=F, color='0000FF'); ws.cell(r,3).font = Font(name=F, color='0000FF')
        ws.cell(r,4,f'=COUNTIFS({R("Speed_Diff")},">="&B{r},{R("Speed_Diff")},"<="&C{r})')
        ws.cell(r,5,f'=D{r}/D$9')
        ws.cell(r,6,f'=AVERAGEIFS({R("Fine_Amount")},{R("Speed_Diff")},">="&B{r},{R("Speed_Diff")},"<="&C{r})')
    ws.cell(9,1,'Total'); ws.cell(9,4,'=SUM(D5:D8)'); ws.cell(9,5,'=SUM(E5:E8)'); ws.cell(9,6,f'=AVERAGE({R("Fine_Amount")})')
    style_range(ws, 5, 9, 1, 6, {2:'#,##0',3:'#,##0',4:'#,##0',5:'0.0%',6:'#,##0'})
    for r in range(5,9):
        ws.cell(r,2).font = Font(name=F, color='0000FF'); ws.cell(r,3).font = Font(name=F, color='0000FF')
    for c in range(1,7): ws.cell(9,c).font = bold; ws.cell(9,c).fill = tot_fill
    ws['A11'] = 'Blue cells are editable band limits (inputs); all other cells are formulas.'; ws['A11'].font = Font(name=F, italic=True, color='595959')
    ws['A13'] = 'Cases over speed limit'; ws['D13'] = f'=SUM({R("Over_Speeding")})'
    ws['A14'] = 'Over-speeding share'; ws['D14'] = '=D13/D9'
    ws['A15'] = 'Avg excess speed of speeders (km/h)'; ws['D15'] = f'=AVERAGEIF({R("Speed_Diff")},">0")'
    for r in (13,14,15): ws.cell(r,1).font = bold; ws.cell(r,4).font = body
    ws['D13'].number_format = '#,##0'; ws['D14'].number_format = '0.0%'; ws['D15'].number_format = '0.0'
    widths(ws, {'A':34,'B':18,'C':18,'D':12,'E':12,'F':16})

    # Sheet: the cleaned data + formula columns (Hour, Age_Group, Speed_Diff...)
    ws = wb.create_sheet('Data')
    header(ws, 1, data_cols + calc_cols)
    for i, rec in enumerate(df[data_cols].itertuples(index=False), start=2):
        for j, v in enumerate(rec, start=1):
            if hasattr(v, 'to_pydatetime'): v = v.to_pydatetime()
            ws.cell(i, j, v)
        ws.cell(i, data_cols.index('Date')+1).number_format = 'dd-mmm-yyyy'
        ws.cell(i, data_cols.index('Time')+1).number_format = 'hh:mm'
        t, a, sl, rs, pv, d = col['Time'], col['Driver_Age'], col['Speed_Limit'], col['Recorded_Speed'], col['Previous_Violations'], col['Date']
        ws[f'{col["Hour"]}{i}'] = f'=HOUR({t}{i})'
        ws[f'{col["Time_Period"]}{i}'] = f'=IF(AND({col["Hour"]}{i}>=6,{col["Hour"]}{i}<=17),"Day","Night")'
        ws[f'{col["Age_Group"]}{i}'] = f'=IF({a}{i}<=25,"18-25",IF({a}{i}<=35,"26-35",IF({a}{i}<=45,"36-45",IF({a}{i}<=60,"46-60","60+"))))'
        ws[f'{col["Speed_Diff"]}{i}'] = f'={rs}{i}-{sl}{i}'
        ws[f'{col["Over_Speeding"]}{i}'] = f'=IF({col["Speed_Diff"]}{i}>0,1,0)'
        ws[f'{col["Repeat_Offender"]}{i}'] = f'=IF({pv}{i}>0,1,0)'
        ws[f'{col["Year"]}{i}'] = f'=YEAR({d}{i})'
    for j in range(1, len(data_cols)+len(calc_cols)+1):
        ws.cell(1,j).alignment = Alignment(horizontal='center', wrap_text=True)
        if j > len(data_cols): ws.cell(1,j).fill = PatternFill('solid', fgColor='548235')
        ws.column_dimensions[L(j)].width = 16
    ws.freeze_panes = 'B2'
    ws.auto_filter.ref = f'A1:{L(len(data_cols)+len(calc_cols))}{LAST}'
    ws.row_dimensions[1].height = 30

    # Sheet: Dashboard - KPI tiles and charts
    ws = ws_dash
    ws.sheet_view.showGridLines = False
    ws['A1'] = 'Indian Traffic Violations - Dashboard'; ws['A1'].font = Font(name=F, bold=True, size=20, color='1F4E78')
    ws['A2'] = f'Source: Indian_Traffic_Violations.csv ({N:,} records). Every number here is a live formula on the Data sheet.'
    ws['A2'].font = Font(name=F, italic=True, color='595959')
    kpis = [
     ('Total Violations', f'=COUNTA({R("Violation_ID")})', '#,##0'),
     ('Total Fines (Rs)', f'=SUM({R("Fine_Amount")})', '#,##0'),
     ('Average Fine (Rs)', f'=AVERAGE({R("Fine_Amount")})', '#,##0'),
     ('Paid Records %', f'=COUNTIF({R("Fine_Paid")},"Yes")/COUNTA({R("Violation_ID")})', '0.0%'),
     ('Over-speeding %', f'=SUM({R("Over_Speeding")})/COUNTA({R("Violation_ID")})', '0.0%'),
     ('Repeat Offenders %', f'=SUM({R("Repeat_Offender")})/COUNTA({R("Violation_ID")})', '0.0%'),
     ('Night Violations %', f'=COUNTIF({R("Time_Period")},"Night")/COUNTA({R("Violation_ID")})', '0.0%'),
     ('Average Driver Age', f'=AVERAGE({R("Driver_Age")})', '0.0'),
    ]
    kfill = PatternFill('solid', fgColor='DDEBF7')
    for i, (lab, f, nf) in enumerate(kpis):
        cidx = 1 + (i % 4) * 3; row = 4 + (i // 4) * 4
        ws.merge_cells(start_row=row, start_column=cidx, end_row=row, end_column=cidx+1)
        ws.merge_cells(start_row=row+1, start_column=cidx, end_row=row+1, end_column=cidx+1)
        a = ws.cell(row, cidx, lab); a.font = Font(name=F, bold=True, size=10, color='595959'); a.fill = kfill; a.alignment = Alignment(horizontal='center')
        ws.cell(row, cidx+1).fill = kfill
        b = ws.cell(row+1, cidx, f); b.font = Font(name=F, bold=True, size=18, color='1F4E78'); b.fill = kfill; b.number_format = nf
        b.alignment = Alignment(horizontal='center'); ws.cell(row+1, cidx+1).fill = kfill
    for c in range(1,13): ws.column_dimensions[L(c)].width = 13
    ws.column_dimensions['C'].width = 3; ws.column_dimensions['F'].width = 3; ws.column_dimensions['I'].width = 3
    c1 = BarChart(); c1.type = 'bar'; c1.title = 'Violations by Type'; c1.style = 10
    c1.add_data(Reference(ws_vt, min_col=2, min_row=4, max_row=VT_LAST), titles_from_data=True)
    c1.set_categories(Reference(ws_vt, min_col=1, min_row=5, max_row=VT_LAST))
    c1.legend = None; c1.roundedCorners = False; c1.x_axis.delete = False; c1.y_axis.delete = False
    c1.height = 8; c1.width = 14
    ws.add_chart(c1, 'A13')
    c2 = LineChart(); c2.title = 'Violations by Hour'; c2.style = 12
    c2.add_data(Reference(ws_hour, min_col=2, min_row=4, max_row=28), titles_from_data=True)
    c2.set_categories(Reference(ws_hour, min_col=1, min_row=5, max_row=28))
    c2.legend = None; c2.roundedCorners = False; c2.x_axis.delete = False; c2.y_axis.delete = False
    c2.height = 8; c2.width = 14
    ws.add_chart(c2, 'G13')
    c3 = BarChart(); c3.type = 'col'; c3.title = 'Violations by Vehicle Type'; c3.style = 10
    c3.add_data(Reference(ws_veh, min_col=2, min_row=4, max_row=VEH_LAST), titles_from_data=True)
    c3.set_categories(Reference(ws_veh, min_col=1, min_row=5, max_row=VEH_LAST))
    c3.legend = None; c3.roundedCorners = False; c3.x_axis.delete = False; c3.y_axis.delete = False
    c3.height = 8; c3.width = 14
    ws.add_chart(c3, 'A30')
    pie = PieChart(); pie.title = 'Fines Paid vs Not Paid'
    pie.add_data(Reference(ws_pay, min_col=2, min_row=4, max_row=6), titles_from_data=True)
    pie.set_categories(Reference(ws_pay, min_col=1, min_row=5, max_row=6))
    pie.roundedCorners = False; pie.height = 8; pie.width = 14
    ws.add_chart(pie, 'G30')

    # Sheet: written findings and recommendations
    ws = ws_find
    ws.sheet_view.showGridLines = False
    ws['A1'] = 'Findings and Recommendations'; ws['A1'].font = title_font
    rows = [
     ('Key findings', None),
     ('Most common violation', 'Drunk Driving (488 cases, 12.2%); the spread between types is small'),
     ('Highest average fine', 'Drunk Driving, but the difference between types is not statistically significant (ANOVA p = 0.47)'),
     ('Over-speeding', '59% of records exceed the limit, by about 35 km/h on average'),
     ('Time of day', 'Day and night are almost equal; peak hour 08:00, quietest 15:00'),
     ('Fine payment', '49.3% of records are marked paid; payment status fields contain inconsistencies'),
     ('Repeat offenders', 'About 83% of cases involve a driver with prior violations'),
     ('Prediction', 'Unpaid-fine classification is an exploratory experiment; compare precision, recall, F1 and ROC AUC with a majority baseline. Do not deploy.'),
     (None, None),
     ('Recommendations', None),
     ('1', 'Improve fine collection: reminders, UPI/online payment, escalating penalties'),
     ('2', 'Treat repeat offenders with licence suspension and follow-up, not only fines'),
     ('3', 'Increase breathalyzer checks (a large share of cases are Not Conducted)'),
     ('4', 'Add speed cameras where over-speeding is concentrated'),
     ('5', 'Deploy extra officers around the 08:00 peak'),
     (None, None),
     ('Data-quality notes', None),
     ('Future dates', 'The source contains dates through Dec 2033. Future-dated records are flagged; the dataset appears synthetic.'),
     ('Inconsistencies', 'Payment status and payment method conflict in many rows; breathalyzer results also conflict with alcohol readings. Review the Data_Quality sheet.'),
     ('Helmet / seatbelt', 'Values do not follow vehicle type (for example Not Applicable for bikes)'),
     ('Source of figures', 'Findings text was written from the Python/SQL analysis of the same file; live numbers are on Dashboard and By_* sheets'),
    ]
    r = 3
    for a, b in rows:
        if a and b is None:
            ws.cell(r,1,a).font = Font(name=F, bold=True, size=12, color='FFFFFF'); ws.cell(r,1).fill = hdr_fill; ws.cell(r,2).fill = hdr_fill
        elif a:
            ws.cell(r,1,a).font = bold; c = ws.cell(r,2,b); c.font = body; c.alignment = Alignment(wrap_text=True, vertical='top')
            ws.cell(r,1).alignment = Alignment(vertical='top')
        r += 1
    widths(ws, {'A':26,'B':110})

    # Dedicated data-quality sheet: formula-driven counts of flagged records.
    ws = wb.create_sheet('Data_Quality')
    title(ws, 'Data Quality Review', 'Flags preserve the source values; they do not silently correct the raw data.')
    header(ws, 4, ['Quality Check', 'Flagged Records', 'Interpretation'])
    quality_rows = [
        ('Future-dated records', f'=SUM({R("Is_Future_Dated")})', 'Date is later than the date this pipeline was run'),
        ('Payment status inconsistencies', f'=COUNTIF({R("Payment_Status_Consistent")},0)', 'Fine_Paid conflicts with Payment_Method'),
        ('Breathalyzer inconsistencies', f'=COUNTIF({R("Breathalyzer_Consistent")},0)', 'Positive/Negative result conflicts with Alcohol_Level threshold'),
        ('Invalid vehicle model year', f'=COUNTIF({R("Vehicle_Model_Year_Valid")},0)', 'Vehicle model year is later than violation year'),
        ('Driver age outside expected range', f'=COUNTIF({R("Driver_Age_Valid")},0)', 'Driver age is outside 18-100'),
        ('Records needing review', f'=SUM({R("Needs_Data_Quality_Review")})', 'At least one quality flag is set; flags may overlap'),
    ]
    for i, (name, formula, note) in enumerate(quality_rows, start=5):
        ws.cell(i, 1, name); ws.cell(i, 2, formula); ws.cell(i, 3, note)
        ws.cell(i, 1).font = bold; ws.cell(i, 2).font = body; ws.cell(i, 2).number_format = '#,##0'
        ws.cell(i, 3).font = body; ws.cell(i, 3).alignment = Alignment(wrap_text=True, vertical='top')
        for c in range(1, 4): ws.cell(i, c).border = box
    ws['A13'] = 'Important'; ws['A13'].font = bold
    ws['B13'] = 'Flags are review indicators, not proof that every flagged value is wrong. The raw source file remains unchanged.'
    ws['B13'].alignment = Alignment(wrap_text=True, vertical='top')
    widths(ws, {'A':38, 'B':20, 'C':72})

    order = ['Dashboard','Findings','Data_Quality','By_Violation','By_Location','By_Vehicle','By_Hour','By_Age_Gender','By_Payment','Weather_x_Violation','Speeding','Data']
    wb._sheets = [wb[n] for n in order]
    wb.calculation.fullCalcOnLoad = True
    wb.save(dest)

