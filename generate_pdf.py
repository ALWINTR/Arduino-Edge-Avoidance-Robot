import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#718096"))
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(letter[0] - 54, 36, page_text)
        self.drawString(54, 36, "Arduino Edge Detection Robot - Student Lab Guide")
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.5)
        self.line(54, 48, letter[0] - 54, 48)
        self.restoreState()

def create_guide_pdf(filename):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#1A365D'),
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#4A5568'),
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=colors.HexColor('#2B6CB0'),
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor('#2D3748'),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor('#2D3748'),
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=body_style,
        leftIndent=15,
        bulletIndent=5,
        spaceAfter=4
    )

    callout_style = ParagraphStyle(
        'Callout',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#742A2A'),
        backColor=colors.HexColor('#FFF5F5'),
        borderColor=colors.HexColor('#FEB2B2'),
        borderWidth=1,
        borderPadding=8,
        spaceBefore=8,
        spaceAfter=8
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor('#1A202C')
    )

    th_style = ParagraphStyle(
        'TH',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white
    )

    td_style = ParagraphStyle(
        'TD',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor('#2D3748')
    )

    story = []

    # Title Banner
    story.append(Paragraph("Autonomous 2WD Edge Detection Robot", title_style))
    story.append(Paragraph("Complete Student Lab Manual & Engineering Reference", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#2B6CB0'), spaceAfter=15))

    # Section 1: Overview
    story.append(Paragraph("1. Project Overview & Learning Objectives", h1_style))
    story.append(Paragraph(
        "An <b>Edge Detection (Cliff Avoidance) Robot</b> is an autonomous mobile system designed to navigate flat surfaces "
        "(such as a desk, tabletop, or raised platform) without ever falling off the ledge. It uses ultrasonic echo ranging "
        "to continuously monitor the ground distance and motor driver logic to reverse immediately upon sensing an edge.",
        body_style
    ))
    story.append(Paragraph("<b>By completing this project, students will master:</b>", body_style))
    story.append(Paragraph("• <b>Acoustic Ranging:</b> How ultrasonic pulses measure physical distances using the speed of sound.", bullet_style))
    story.append(Paragraph("• <b>H-Bridge Motor Control:</b> Directing DC motors via logic pins and controlling speed using PWM.", bullet_style))
    story.append(Paragraph("• <b>Power Architecture:</b> Isolating motor inductive noise and establishing a Common Ground reference.", bullet_style))
    story.append(Paragraph("• <b>Closed-Loop Reactive Control:</b> Reading real-time sensor feedback and triggering immediate safety states.", bullet_style))

    # Section 2: Hardware Components
    story.append(Paragraph("2. Bill of Materials (Hardware Components)", h1_style))
    
    bom_data = [
        [Paragraph("Component", th_style), Paragraph("Qty", th_style), Paragraph("Key Role / Function", th_style)],
        [Paragraph("Arduino Uno / Nano", td_style), Paragraph("1", td_style), Paragraph("Microcontroller 'Brain' that reads sensors and computes drive decisions.", td_style)],
        [Paragraph("HC-SR04 Ultrasonic Sensor", td_style), Paragraph("2", td_style), Paragraph("Acoustic 'Eyes' angled toward the floor (Left and Right).", td_style)],
        [Paragraph("L298N Motor Driver", td_style), Paragraph("1", td_style), Paragraph("Dual H-Bridge module that amplifies low-power Arduino signals to drive motors.", td_style)],
        [Paragraph("TT DC Gear Motors (BO)", td_style), Paragraph("2", td_style), Paragraph("Drive motors (1:48 reduction) paired with rubber wheels.", td_style)],
        [Paragraph("Battery Pack (7.4V - 9V)", td_style), Paragraph("1", td_style), Paragraph("Dedicated high-current power source for the motors.", td_style)],
        [Paragraph("Robot Chassis + Caster Wheel", td_style), Paragraph("1", td_style), Paragraph("Physical platform providing 2WD mobility and stable sensor mounting.", td_style)],
        [Paragraph("Jumper Wires & Breadboard", td_style), Paragraph("1", td_style), Paragraph("Point-to-point connections and 5V/GND power distribution rails.", td_style)]
    ]
    
    t_bom = Table(bom_data, colWidths=[130, 35, 335])
    t_bom.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2B6CB0')),
        ('ALIGN', (1,0), (1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_bom)
    story.append(Spacer(1, 10))

    # Section 3: Scientific Principles
    story.append(Paragraph("3. How It Works (The Science & Mathematics)", h1_style))
    story.append(Paragraph("<b>A. How the HC-SR04 Ultrasonic Sensor Measures Distance</b>", h2_style))
    story.append(Paragraph(
        "The sensor has two metallic cylinders: a <b>Transmitter (Trigger)</b> and a <b>Receiver (Echo)</b>. "
        "The Arduino triggers an ultrasonic sound burst at 40 kHz. The sound wave travels forward, bounces off the floor, "
        "and returns to the receiver. The sensor sets the Echo pin HIGH for the exact duration of the round trip.",
        body_style
    ))
    story.append(Paragraph(
        "Sound travels through air at approximately <b>343 meters/second</b> (or <b>0.0343 cm/microsecond</b>). "
        "Because the sound travels to the object and back, the one-way distance formula is:",
        body_style
    ))
    
    formula_data = [[
        Paragraph("<font size=10><b>Distance (cm) = (Echo Pulse Duration in microseconds × 0.0343) / 2</b></font><br/>"
                  "<i>In Arduino code: <code>distance = duration * 0.01715;</code></i>", td_style)
    ]]
    t_form = Table(formula_data, colWidths=[500])
    t_form.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#EDF2F7')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E0')),
        ('PADDING', (0,0), (-1,-1), 8),
        ('ALIGN', (0,0), (-1,-1), 'CENTER')
    ]))
    story.append(t_form)
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>B. The Edge Detection Geometry</b>", h2_style))
    story.append(Paragraph(
        "• <b>Normal Surface:</b> Sensors are pointed downward at a 45° angle. The floor is 5 to 7 cm away. Readings remain stable.<br/>"
        "• <b>Edge Detected:</b> When a wheel approaches a table edge, the sensor sticks over the ledge. The ultrasonic beam shoots "
        "into empty air or hits the distant ground below (reading > 12 cm or timing out). The robot detects that the floor has disappeared!",
        body_style
    ))

    story.append(Paragraph("<b>C. How the L298N Motor Driver Works</b>", h2_style))
    story.append(Paragraph(
        "An Arduino pin outputs at most 5V and 20mA—not enough to power a motor. The L298N acts as an electronic switch (H-Bridge). "
        "By setting its direction inputs (IN1, IN2, IN3, IN4), we steer electric current forward or backward through each motor. "
        "By feeding a <b>PWM (Pulse Width Modulation)</b> signal to ENA and ENB, the Arduino dims or boosts average voltage to control speed.",
        body_style
    ))

    story.append(PageBreak())

    # Page 2: Pinout & Wiring
    story.append(Paragraph("4. Complete Pinout & Wiring Guide", h1_style))
    story.append(Paragraph(
        "Carefully make each connection as shown in the tables below. Double check every wire before applying battery power.",
        body_style
    ))

    story.append(Paragraph("<b>Subsystem 1: Ultrasonic Sensors</b>", h2_style))
    pin_sensors = [
        [Paragraph("Sensor Pin", th_style), Paragraph("Arduino Pin", th_style), Paragraph("Function & Wire Color Recommendation", th_style)],
        [Paragraph("Left Sensor VCC", td_style), Paragraph("5V Rail", td_style), Paragraph("5V Positive Power (Red wire)", td_style)],
        [Paragraph("Left Sensor GND", td_style), Paragraph("GND Rail", td_style), Paragraph("Ground Reference (Black wire)", td_style)],
        [Paragraph("Left Sensor Trig", td_style), Paragraph("Digital D9", td_style), Paragraph("Sends 10us ultrasonic trigger pulse (Yellow)", td_style)],
        [Paragraph("Left Sensor Echo", td_style), Paragraph("Digital D8", td_style), Paragraph("Receives echo duration pulse (Green)", td_style)],
        [Paragraph("Right Sensor VCC", td_style), Paragraph("5V Rail", td_style), Paragraph("5V Positive Power (Red wire)", td_style)],
        [Paragraph("Right Sensor GND", td_style), Paragraph("GND Rail", td_style), Paragraph("Ground Reference (Black wire)", td_style)],
        [Paragraph("Right Sensor Trig", td_style), Paragraph("Digital D7", td_style), Paragraph("Sends 10us ultrasonic trigger pulse (Orange)", td_style)],
        [Paragraph("Right Sensor Echo", td_style), Paragraph("Digital D6", td_style), Paragraph("Receives echo duration pulse (Blue)", td_style)]
    ]
    t_pins = Table(pin_sensors, colWidths=[120, 90, 290])
    t_pins.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2B6CB0')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('PADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_pins)
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Subsystem 2: L298N Motor Driver Logic</b>", h2_style))
    pin_motors = [
        [Paragraph("L298N Terminal", th_style), Paragraph("Arduino Pin", th_style), Paragraph("Role & Control Description", th_style)],
        [Paragraph("ENA (Remove Jumper)", td_style), Paragraph("Digital D10 (PWM)", td_style), Paragraph("Left Motor Speed control (0 - 255)", td_style)],
        [Paragraph("IN1", td_style), Paragraph("Digital D12", td_style), Paragraph("Left Motor Direction 1", td_style)],
        [Paragraph("IN2", td_style), Paragraph("Digital D11", td_style), Paragraph("Left Motor Direction 2", td_style)],
        [Paragraph("IN3", td_style), Paragraph("Digital D3", td_style), Paragraph("Right Motor Direction 1", td_style)],
        [Paragraph("IN4", td_style), Paragraph("Digital D4", td_style), Paragraph("Right Motor Direction 2", td_style)],
        [Paragraph("ENB (Remove Jumper)", td_style), Paragraph("Digital D5 (PWM)", td_style), Paragraph("Right Motor Speed control (0 - 255)", td_style)]
    ]
    t_mot = Table(pin_motors, colWidths=[120, 90, 290])
    t_mot.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2B6CB0')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('PADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_mot)
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Subsystem 3: High-Current Power & Motors</b>", h2_style))
    pin_pwr = [
        [Paragraph("From Component", th_style), Paragraph("To Destination", th_style), Paragraph("Crucial Engineering Rule", th_style)],
        [Paragraph("Battery Positive (+)", td_style), Paragraph("L298N 12V Screw Terminal", td_style), Paragraph("Supplies raw battery voltage to drive motors.", td_style)],
        [Paragraph("Battery Negative (-)", td_style), Paragraph("L298N GND Screw Terminal", td_style), Paragraph("Must connect directly to the driver ground.", td_style)],
        [Paragraph("Arduino GND Pin", td_style), Paragraph("L298N GND Screw Terminal", td_style), Paragraph("<b>MANDATORY COMMON GROUND!</b> Enables signal reference.", td_style)],
        [Paragraph("L298N OUT1 & OUT2", td_style), Paragraph("Left DC Motor Terminals", td_style), Paragraph("Drives left wheel.", td_style)],
        [Paragraph("L298N OUT3 & OUT4", td_style), Paragraph("Right DC Motor Terminals", td_style), Paragraph("Drives right wheel.", td_style)]
    ]
    t_pwr = Table(pin_pwr, colWidths=[120, 140, 240])
    t_pwr.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#C53030')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('PADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#FFF5F5')])
    ]))
    story.append(t_pwr)
    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "<b>WARNING - The Common Ground Rule:</b> Never power the motors from the Arduino's 5V pin! "
        "Motors create huge inductive voltage spikes that will freeze or destroy the microcontroller. "
        "Always use an external battery for the L298N, and ALWAYS connect Battery (-) to Arduino GND so they share 0V.",
        callout_style
    ))

    story.append(PageBreak())

    # Page 3: Wiring Schematic Diagram
    story.append(Paragraph("5. Visual System Architecture & Wiring Diagram", h1_style))
    
    diagram_text = """
    +-----------------------------+               +--------------------------------------+
    |    EXTERNAL BATTERY PACK    |               |         L298N MOTOR DRIVER           |
    |    (7.4V - 9.0V DC)         |               |                                      |
    |   [+] POSITIVE -------------+-------------> | 12V (Power Input)                    |
    |   [-] NEGATIVE -----+       |               |                                      |
    +---------------------|-------+               | GND (Power Ground) <---+             |
                          |                       |                        |             |
                          +---------------------> | GND (Terminal Block) --+             |
                                                  |                                      |
                                                  | OUT1 / OUT2 --------> [LEFT MOTOR]   |
                                                  | OUT3 / OUT4 --------> [RIGHT MOTOR]  |
                                                  +--------------------------------------+
                                                      |   |   |   |   |   |
                                                     ENA IN1 IN2 IN3 IN4 ENB
                                                      |   |   |   |   |   |
    +---------------------------------------------+   |   |   |   |   |   |
    |                 ARDUINO UNO                 |   |   |   |   |   |   |
    |                                             |   |   |   |   |   |   |
    |  GND ---------------------------------------+---+   |   |   |   |   |  (COMMON GND)
    |  D10 (PWM) ---------------------------------+-------+   |   |   |   |  (Left Speed)
    |  D12 ---------------------------------------+-----------+   |   |   |  (Left Dir 1)
    |  D11 ---------------------------------------+---------------+   |   |  (Left Dir 2)
    |  D3  ---------------------------------------+-------------------+   |  (Right Dir 1)
    |  D4  ---------------------------------------+-----------------------+  (Right Dir 2)
    |  D5  (PWM) ---------------------------------+-------------------------- (Right Speed)
    |                                             |
    |  D9  -------------> [Left Trig]             |
    |  D8  <------------- [Left Echo]             |       +------------------------------+
    |  D7  -------------> [Right Trig]            |       |     BREADBOARD POWER RAILS   |
    |  D6  <------------- [Right Echo]            |       |                              |
    |  5V  ---------------------------------------+-----> | [+] Red Rail   (Sensors VCC) |
    |  GND ---------------------------------------+-----> | [-] Blue Rail  (Sensors GND) |
    +---------------------------------------------+       +------------------------------+
    """
    
    diag_table = Table([[Paragraph(f"<pre>{diagram_text}</pre>", code_style)]], colWidths=[500])
    diag_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F7FAFC')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E0')),
        ('PADDING', (0,0), (-1,-1), 6)
    ]))
    story.append(diag_table)
    story.append(Spacer(1, 10))

    # Section 6: Control Logic & State Flow
    story.append(Paragraph("6. Autonomous Control Logic & Decision Flow", h1_style))
    story.append(Paragraph(
        "The robot operates on a reactive <b>Sense-Think-Act loop</b> running at approximately 50 cycles per second:",
        body_style
    ))
    
    logic_data = [
        [Paragraph("Left Distance", th_style), Paragraph("Right Distance", th_style), Paragraph("Internal State", th_style), Paragraph("Motor Action Executed", th_style)],
        [Paragraph("≤ 12 cm (Safe)", td_style), Paragraph("≤ 12 cm (Safe)", td_style), Paragraph("SAFE_GROUND", td_style), Paragraph("Drive straight Forward at CRUISE_SPEED (85)", td_style)],
        [Paragraph("> 12 cm (Edge)", td_style), Paragraph("≤ 12 cm (Safe)", td_style), Paragraph("EDGE_DETECTED", td_style), Paragraph("Stop immediately -> Reverse 600ms -> Pause", td_style)],
        [Paragraph("≤ 12 cm (Safe)", td_style), Paragraph("> 12 cm (Edge)", td_style), Paragraph("EDGE_DETECTED", td_style), Paragraph("Stop immediately -> Reverse 600ms -> Pause", td_style)],
        [Paragraph("> 12 cm (Edge)", td_style), Paragraph("> 12 cm (Edge)", td_style), Paragraph("CLIFF_AHEAD", td_style), Paragraph("Stop immediately -> Reverse 600ms -> Pause", td_style)]
    ]
    t_logic = Table(logic_data, colWidths=[90, 90, 100, 220])
    t_logic.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2B6CB0')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('PADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')])
    ]))
    story.append(t_logic)
    story.append(Spacer(1, 8))

    story.append(PageBreak())

    # Page 4: Complete Code & Troubleshooting
    story.append(Paragraph("7. Complete Annotated Arduino Code", h1_style))
    story.append(Paragraph(
        "Here is the clean, verified Arduino code flashed to the robot. Review each function to understand how the hardware is driven:",
        body_style
    ))

    code_snippet = """// Pins for Ultrasonic Sensors
const int LEFT_TRIG_PIN = 9,  LEFT_ECHO_PIN = 8;
const int RIGHT_TRIG_PIN = 7, RIGHT_ECHO_PIN = 6;

// Pins for L298N Motor Driver
const int ENA = 10; // Left Speed (PWM)
const int IN1 = 12, IN2 = 11; // Left Direction
const int IN3 = 3,  IN4 = 4;  // Right Direction
const int ENB = 5;  // Right Speed (PWM)

// Calibration Constants
const float EDGE_THRESHOLD_CM = 12.0;
const int CRUISE_SPEED  = 85;  // Slow forward crawl
const int REVERSE_SPEED = 75;  // Smooth backward speed

void setup() {
  Serial.begin(9600); // Open Serial Monitor at 9600 baud
  pinMode(LEFT_TRIG_PIN, OUTPUT);  pinMode(LEFT_ECHO_PIN, INPUT);
  pinMode(RIGHT_TRIG_PIN, OUTPUT); pinMode(RIGHT_ECHO_PIN, INPUT);
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT); pinMode(ENB, OUTPUT);
  stopMotors();
}

float getDistance(int trigPin, int echoPin) {
  digitalWrite(trigPin, LOW); delayMicroseconds(2);
  digitalWrite(trigPin, HIGH); delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  unsigned long duration = pulseIn(echoPin, HIGH, 15000);
  if (duration == 0) return 999.0; // Timeout = deep drop / open air
  return duration * 0.01715;       // Convert us to cm
}

void forward() {
  analogWrite(ENA, CRUISE_SPEED); analogWrite(ENB, CRUISE_SPEED);
  digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW);
  digitalWrite(IN3, HIGH); digitalWrite(IN4, LOW);
}

void reverse() {
  analogWrite(ENA, REVERSE_SPEED); analogWrite(ENB, REVERSE_SPEED);
  digitalWrite(IN1, LOW); digitalWrite(IN2, HIGH);
  digitalWrite(IN3, LOW); digitalWrite(IN4, HIGH);
}

void stopMotors() {
  analogWrite(ENA, 0); analogWrite(ENB, 0);
  digitalWrite(IN1, LOW); digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW); digitalWrite(IN4, LOW);
}

void loop() {
  float leftDist = getDistance(LEFT_TRIG_PIN, LEFT_ECHO_PIN);
  delay(10); // Dissipate echo crosstalk
  float rightDist = getDistance(RIGHT_TRIG_PIN, RIGHT_ECHO_PIN);

  bool edgeDetected = (leftDist > EDGE_THRESHOLD_CM || rightDist > EDGE_THRESHOLD_CM);

  if (edgeDetected) {
    stopMotors(); delay(100);
    reverse();    delay(600); // Back away from edge
    stopMotors(); delay(200);
  } else {
    forward();
  }
  delay(20);
}"""

    code_table = Table([[Paragraph(f"<pre>{code_snippet}</pre>", code_style)]], colWidths=[500])
    code_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F7FAFC')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E0')),
        ('PADDING', (0,0), (-1,-1), 6)
    ]))
    story.append(code_table)
    story.append(Spacer(1, 10))

    # Section 8: Troubleshooting
    story.append(Paragraph("8. Student Troubleshooting Checklist", h1_style))
    story.append(Paragraph("<b>Q1: The Serial Monitor shows nothing or garbage characters?</b><br/>"
                           "• <b>Fix:</b> Make sure the Serial Monitor baud rate in the bottom right corner is set to exactly <b>9600 baud</b>.", bullet_style))
    story.append(Paragraph("<b>Q2: Getting 'Error: cannot open port COM: Access is denied' when uploading?</b><br/>"
                           "• <b>Fix:</b> You have the Serial Monitor window open. Close the Serial Monitor tab before clicking Upload.", bullet_style))
    story.append(Paragraph("<b>Q3: Motors buzz or hum but wheels don't turn?</b><br/>"
                           "• <b>Fix:</b> Your battery pack voltage is too low, or PWM is below motor gearbox friction. "
                           "Recharge your batteries or increase `CRUISE_SPEED` from 85 to 100.", bullet_style))
    story.append(Paragraph("<b>Q4: One wheel turns forward and the other turns backward?</b><br/>"
                           "• <b>Fix:</b> Motor polarity is reversed. Swap the two wires of that motor on the L298N terminal block.", bullet_style))
    story.append(Paragraph("<b>Q5: False edge triggers on smooth table surfaces?</b><br/>"
                           "• <b>Fix:</b> Ultrasonic sound bounces away if the sensor angle is too steep. Tilt the sensors slightly more vertical (around 45° to 60°), and ensure they are at least 4 cm above the tabletop.", bullet_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF generated successfully: {filename}")

if __name__ == '__main__':
    target_path = sys.argv[1] if len(sys.argv) > 1 else "Edge_Detection_Robot_Student_Guide.pdf"
    create_guide_pdf(target_path)
