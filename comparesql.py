from typing import List

def getColums(a: List[List]):
    columns=[]
    ncols=0
    for irow in range(len(a)):
        arow=a[irow]
        ncols=len(arow)
        break
    for icol in range(ncols):
        columns.append([])

    for irow in range(len(a)):
        arow=a[irow]
        for icol in range(len(arow)):
           columns[icol].append(arow[icol])
    return columns

def sortAlsoNone(s):
    if s == None:
        return ''
    return s

def colsAreEqual(a,b):
    aso=a
    #aso.sort()
    aso=sorted(aso, key=lambda s: sortAlsoNone(s) )
    bso=b
    #bso.sort()
    bso=sorted(bso, key=lambda s: sortAlsoNone(s) )
    for irow in range(len(aso)):
        if aso[irow] != bso[irow]:
            return False
    return True

def compare(ao: List[List], refo: List[List]):
    a=getColums(ao)
    ref=getColums(refo)
    if len(ref)>len(a):
        print(len(ref),' ',len((a)))
        return False
    if len(ref) == 0:
        return len(a)==0
    if len(ref[0])!=len(a[0]):
        return False
    
    for colref in ref:
        found=False
        for cola in a:
            if colsAreEqual(colref,cola):
                found=True
                break
        if not found:
            return False
    return True


def test_equal01():
  a=[['JERRY JORDON', 143.71], ['ANGELA HERNANDEZ', 140.64000000000001], ['STANLEY SCROGGINS', 139.70000000000002], ['MIRIAM MCKINNEY', 135.74], ['JAMES GANNON', 131.70000000000002], ['DEBBIE REYES', 130.68], ['TERESA ROGERS', 128.71], ['TERRY CARLSON', 127.71000000000001], ['JOANNE ROBERTSON', 127.66000000000001], ['CATHY SPENCER', 122.71000000000001], ['JAMIE WAUGH', 118.75], ['MARY SMITH', 118.68], ['MARLENE WELCH', 117.74000000000001], ['HEATHER MORRIS', 115.7], ['ANGEL BARCLAY', 115.68], ['EARL SHANKS', 111.73], ['JULIAN VEST', 109.72], ['LISA ANDERSON', 106.76], ['FREDERICK ISBELL', 105.79], ['CLARENCE GAMEZ', 104.7], ['BRUCE SCHWARZ', 103.77000000000001], ['RON DELUCA', 103.77000000000001], ['PHILLIP HOLM', 101.74000000000001], ['RICARDO MEADOR', 99.79], ['KURT EMMONS', 99.77000000000001], ['GWENDOLYN MAY', 98.75], ['REBECCA SCOTT', 89.76], ['KRISTEN CHAVEZ', 87.82000000000001], ['RACHEL BARNES', 84.78], ['TONY CARRANZA', 74.78], ['TERRY GRISSOM', 72.8]]
  b=[["MARY SMITH", 118.68], ["LISA ANDERSON", 106.76], ["ANGELA HERNANDEZ", 140.64000000000001], ["REBECCA SCOTT", 89.76], ["HEATHER MORRIS", 115.7], ["TERESA ROGERS", 128.71], ["RACHEL BARNES", 84.78], ["DEBBIE REYES", 130.68], ["JOANNE ROBERTSON", 127.66000000000001], ["CATHY SPENCER", 122.71000000000001], ["KRISTEN CHAVEZ", 87.82000000000001], ["MARLENE WELCH", 117.74000000000001], ["TERRY CARLSON", 127.71000000000001], ["GWENDOLYN MAY", 98.75], ["MIRIAM MCKINNEY", 135.74], ["JAMES GANNON", 131.70000000000002], ["JERRY JORDON", 143.71], ["TERRY GRISSOM", 72.8], ["BRUCE SCHWARZ", 103.77000000000001], ["PHILLIP HOLM", 101.74000000000001], ["CLARENCE GAMEZ", 104.7], ["EARL SHANKS", 111.73], ["TONY CARRANZA", 73.79], ["STANLEY SCROGGINS", 139.70000000000002], ["FREDERICK ISBELL", 105.79], ["RICARDO MEADOR", 99.79], ["ANGEL BARCLAY", 115.68], ["RON DELUCA", 103.77000000000001], ["JAMIE WAUGH", 118.75], ["KURT EMMONS", 99.77000000000001], ["JULIAN VEST", 109.72]]
  return compare(a,b)


if not test_equal01():
  print("Error in compare function")