"""Build a fictional three-page diagnostic fixture. Run python -m writing.demo.

The deliberate weaknesses are an unsubstantiated summary, a wrong total in the
second page header, undersized table text, an orphan heading, an unresolved
cross-reference and an incomplete disclosure sharing the final solution page.
The figure and table do reconcile. No actual team, utility or contest is involved.
"""
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

TARGET=Path(__file__).with_name("demo.pdf")
TEAM="2734567"
W,H=letter
LEFT,RIGHT=52,560
INK="#163349"
TEXT="#23394A"
SOFT="#4D6471"
TEAL="#056C6B"
LIGHT="#EAF4F2"
LINE="#C5D6D7"
GOLD="#B35025"
PALE="#FBEAE0"
WHITE="#FFFFFF"
ORDERS=[("North Quay",40,8),("East Bank",32,14),("South Pier",28,18)]


class Draft:
    def __init__(self,path):
        self.c=Canvas(str(path),pagesize=letter,invariant=1,pageCompression=1)
        self.c.setAuthor("")
        self.c.setTitle("Alder Bay | Fictional editing exercise")
        self.c.setSubject("Practice copy with deliberate layout and argument gaps")

    def label(self,x,y,s,size=12,font="Helvetica",color=TEXT,align="left"):
        c=self.c
        width=c.stringWidth(s,font,size)
        start=x if align=="left" else x-width if align=="right" else x-width/2
        if start<LEFT-1 or start+width>RIGHT+1:
            raise ValueError(f"Line exceeds the text area: {s}")
        c.setFillColor(HexColor(color))
        c.setFont(font,size)
        c.drawString(start,H-y,s)

    def paragraph(self,y,s,x=LEFT,width=RIGHT-LEFT,size=13.5,leading=19,font="Times-Roman",color=TEXT):
        for line in simpleSplit(s,font,size,width):
            self.label(x,y,line,size,font,color)
            y+=leading
        return y

    def line(self,x1,y1,x2,y2,color=LINE,width=.8):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(width)
        self.c.line(x1,H-y1,x2,H-y2)

    def box(self,x,y,w,h,color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x,H-y-h,w,h,fill=1,stroke=0)

    def head(self,n):
        self.label(LEFT,35,f"Team # {TEAM}",12,"Helvetica-Bold",INK)
        self.label(W/2,35,"FICTIONAL PRACTICE DRAFT",12,"Helvetica-Bold",TEAL,"center")
        self.label(RIGHT,35,f"Page {n} of {4 if n==2 else 3}",12,"Helvetica",INK,"right")
        self.line(LEFT,48,RIGHT,48,TEAL,1.1)

    def foot(self,n):
        self.line(LEFT,748,RIGHT,748)
        self.label(LEFT,769,"Invented case and data  /  Deliberate errors for review",12,"Helvetica",SOFT)
        self.label(RIGHT,769,f"AB  /  0{n}",12,"Helvetica-Bold",TEAL,"right")
        self.c.showPage()

    def heading(self,y,title):
        self.label(LEFT,y,title,21,"Times-Bold",INK)

    def summary(self):
        self.head(1)
        self.label(LEFT,81,"2027 MCM/ICM Summary Sheet",13,"Helvetica-Bold",TEAL)
        self.label(RIGHT,81,"Problem Chosen D",13,"Helvetica-Bold",TEAL,"right")
        self.label(LEFT,142,"One depot, three districts",36,"Times-Bold",INK)
        self.label(LEFT,172,"How should Alder Bay divide its weekly water deliveries?",16,"Times-Italic",SOFT)
        self.heading(218,"Summary")
        y=self.paragraph(246,"We study how a town should distribute truckloads of water when its depot cannot fill every order. Each district starts the week with a different amount in storage. A large order may therefore represent a small immediate need.")
        y=self.paragraph(y+10,"Our rule ranks districts by the gap between orders and stored water. We serve the largest gap first and move to the next district when that order is filled. The dispatcher can run the rule using the same worksheet that records the weekly orders.")
        self.paragraph(y+10,"It is worth noting that the method is highly accurate. We recommend adopting it across the town whenever deliveries are limited.")
        self.box(LEFT,441,RIGHT-LEFT,207,LIGHT)
        self.label(70,469,"DELIVERY NETWORK",12,"Helvetica-Bold",TEAL)
        self.label(542,469,"Schematic",12,"Helvetica-Oblique",SOFT,"right")
        self.box(76,518,131,61,TEAL)
        self.label(141.5,544,"Alder Bay",15,"Helvetica-Bold",WHITE,"center")
        self.label(141.5,563,"Water depot",12,"Helvetica",WHITE,"center")
        self.line(207,548,275,548,TEAL,1.7)
        for i,(name,_,_) in enumerate(ORDERS):
            yy=500+48*i
            self.line(275,548,275,yy,TEAL,1.7)
            self.line(275,yy,365,yy,TEAL,1.7)
            self.c.setFillColor(HexColor(TEAL))
            self.c.circle(365,H-yy,4,fill=1,stroke=0)
            self.label(382,yy+4,name,13,"Helvetica-Bold",INK)
        self.label(70,632,"Each truck serves a single district per trip.",12,"Helvetica",SOFT)
        self.label(LEFT,692,"Keywords",12,"Helvetica-Bold",INK)
        self.label(128,692,"water allocation, service shortfall, dispatch priority",12,"Helvetica",TEXT)
        self.foot(1)

    def method(self):
        self.head(2)
        self.heading(88,"1  Assumptions")
        self.paragraph(118,"We assume that each truck carries the same load and that storage is available at the start of the week. Orders are fixed until the next dispatch. The depot can send 42 full loads, and each trip ends in a single district.")
        self.heading(209,"2  Model development")
        self.paragraph(238,"For district j, let D denote its order and I its initial inventory. We first calculate the shortfall S in truckloads. Inventory above the weekly order does not carry a negative shortfall.")
        self.box(LEFT,300,RIGHT-LEFT,54,LIGHT)
        self.label(W/2,334,"S = max(D - I, 0)",20,"Times-Italic",INK,"center")
        self.label(541,333,"(1)",13,"Times-Roman",SOFT,"right")
        self.paragraph(382,"We sort districts by decreasing shortfall. For each district, we send the smaller of its shortfall and the supply still available. We then deduct that shipment from the remaining supply.")
        self.label(LEFT,461,"Table 1.  Weekly orders and assigned deliveries",13,"Helvetica-Bold",INK)
        self.box(LEFT,477,RIGHT-LEFT,30,INK)
        cols=[65,282,365,454,546]
        for i,s in enumerate(("District","Orders","In stock","Shortfall","Assigned")):
            self.label(cols[i],497,s,10.5,"Helvetica-Bold",WHITE,"left" if not i else "right")
        remaining=42
        self.outcomes=[]
        for j,(name,demand,stock) in enumerate(ORDERS):
            gap=max(demand-stock,0)
            assigned=min(gap,remaining)
            self.outcomes.append((name,gap,assigned))
            remaining-=assigned
            y=508+j*30
            if j==1:self.box(LEFT,y,RIGHT-LEFT,30,LIGHT)
            for i,s in enumerate((name,demand,stock,gap,assigned)):
                self.label(cols[i],y+20,str(s),12.5,"Helvetica",TEXT,"left" if not i else "right")
        self.line(LEFT,599,RIGHT,599)
        self.label(LEFT,616,"All quantities are truckloads. The worksheet is fictional.",10,"Helvetica-Oblique",SOFT)
        self.paragraph(652,"The allocation uses every available trip. We used the order in Table 1 to keep track of the remaining supply after each stop.")
        self.heading(721,"3  Results")
        self.foot(2)

    def results(self):
        self.head(3)
        self.paragraph(84,"Deliveries cover 42 of the 60 loads needed after inventory is deducted. North Quay receives all 32 loads it needs. The remaining ten trips serve East Bank, and South Pier receives no deliveries.")
        self.label(LEFT,171,"Shortfall after allocation",15,"Helvetica-Bold",INK)
        self.box(340,161,11,11,TEAL)
        self.label(357,171,"Assigned",12,"Helvetica",SOFT)
        self.box(438,161,11,11,GOLD)
        self.label(455,171,"Unfilled",12,"Helvetica",SOFT)
        for i,(name,gap,assigned) in enumerate(self.outcomes):
            y=195+i*34
            self.label(LEFT,y+15,name,12,"Helvetica",TEXT)
            if assigned:self.box(151,y,assigned*10,21,TEAL)
            if gap>assigned:self.box(151+assigned*10,y,(gap-assigned)*10,21,GOLD)
            self.label(151+gap*10+10,y+15,str(gap),12,"Helvetica-Bold",INK)
        self.label(LEFT,315,"Figure 1.  Assigned and unfilled loads by district. Labels show the original gap.",12,"Times-Italic",SOFT)
        self.paragraph(352,"As shown in Figure ??, the rule concentrates deliveries in the first two districts. The result proves that the policy always protects residents with small orders.")
        self.heading(419,"4  Recommendation")
        self.paragraph(447,"We recommend using the rule at the next dispatch. The coordinator can copy the weekly orders and inventory counts from the town worksheet [1].")
        self.heading(521,"References")
        self.label(LEFT,548,"[1] Alder Bay. Weekly dispatch worksheet. Fictional teaching material, 2027.",13,"Times-Roman",TEXT)
        self.line(LEFT,578,RIGHT,578)
        self.heading(614,"Report on Use of AI")
        self.paragraph(644,"Illustrative entry only. A fictional editing assistant was asked to shorten the summary. Its model version, input and output have been left out of this practice draft.")
        self.foot(3)

    def save(self):
        self.summary()
        self.method()
        self.results()
        self.c.save()


def build(path=TARGET):
    """Recreate the same three-page practice draft at the supplied path."""
    path=Path(path)
    Draft(path).save()
    return path


if __name__=="__main__":
    print(build())
