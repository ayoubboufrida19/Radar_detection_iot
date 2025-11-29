import processing.serial.*;

Serial myPort;
String angle = "";
String distance = "";
String data = "";
String noObject = "";
float pixDistance = 0;
int iAngle = 0, iDistance = 0;
int index1 = 0;
PFont orcFont;

void setup() {
  size(1200, 700);
  smooth();
  // adapte le port COM si besoin
  myPort = new Serial(this, "COM3", 115200);
  myPort.bufferUntil('.');
  // optional font
  // orcFont = createFont("Arial", 14);
  // textFont(orcFont);
}

void draw() {
  // background fade effect
  fill(0, 0, 0, 10);
  rect(0, 0, width, height);
  drawRadar();
  drawLine();
  drawObject();
  drawText();
}

void serialEvent(Serial p) {
  String s = p.readStringUntil('.');
  if (s == null) return;
  s = s.trim();
  if (s.endsWith(".")) s = s.substring(0, s.length()-1);
  // format attendu : "angle,distance" (ex: "45,120.")
  String[] parts = split(s, ',');
  if (parts.length >= 2) {
    try {
      angle = parts[0].trim();
      distance = parts[1].trim();
      iAngle = int(angle);
      iDistance = int(distance);
    } catch (Exception e) {
      // ignore malformed packet
    }
  }
}

void drawRadar() {
  pushMatrix();
  translate(width/2, height - height*0.074);
  noFill();
  strokeWeight(2);
  stroke(98, 245, 31);
  // concentric arcs
  float[] sizes = { (width - width*0.062), (width - width*0.27), (width - width*0.479), (width - width*0.687) };
  for (float s : sizes) {
    arc(0, 0, s, s, PI, TWO_PI);
  }
  // radial lines
  line(-width/2, 0, width/2, 0);
  for (int a = 30; a <= 150; a += 30) {
    line(0, 0, -width/2*cos(radians(a)), -width/2*sin(radians(a)));
  }
  popMatrix();
}

void drawObject() {
  pushMatrix();
  translate(width/2, height - height*0.074);
  strokeWeight(9);
  stroke(255, 10, 10);

  // Convertir la distance (cm) en pixels (ajuste maxRangeCm si besoin)
  float maxRangeCm = 200.0; // 200 cm = 2 m ; adapte selon ton capteur
  float maxRadius = (height - height*0.1666) * 0.9; // rayon max utilisable
  float r = map(constrain(iDistance, 0, maxRangeCm), 0, maxRangeCm, 0, maxRadius);

  // dessiner point si dans range visuel
  if (iDistance > 0 && iDistance <= maxRangeCm) {
    float x = r * cos(radians(iAngle));
    float y = -r * sin(radians(iAngle));
    point(x, y);
    // small marker line
    line(0, 0, x, y);
  }
  popMatrix();
}

void drawLine() {
  pushMatrix();
  strokeWeight(3);
  stroke(30, 250, 60, 150);
  translate(width/2, height - height*0.074);
  float sweepLen = (height - height*0.12);
  float x = sweepLen * cos(radians(iAngle));
  float y = -sweepLen * sin(radians(iAngle));
  line(0, 0, x, y);
  popMatrix();
}

void drawText() {
  pushMatrix();

  if (iDistance > 0 && iDistance <= 200) {
    noObject = "In Range";
  } else {
    noObject = "Out of Range";
  }

  // bottom panel
  fill(0);
  noStroke();
  rect(0, height - height*0.0648, width, height*0.0648);

  fill(98, 245, 31);
  textSize(18);
  text("10cm", width - width*0.3854, height - height*0.0833);
  text("20cm", width - width*0.281, height - height*0.0833);
  text("30cm", width - width*0.177, height - height*0.0833);
  text("40cm", width - width*0.0729, height - height*0.0833);

  textSize(28);
  text("Radar System", width*0.05, height - height*0.02);
  text("Angle: " + iAngle + " °", width*0.4, height - height*0.02);
  text("Distance: " , width*0.65, height - height*0.02);

  if (iDistance > 0 && iDistance <= 200) {
    text(iDistance + " cm", width*0.78, height - height*0.02);
  } else {
    text("  ", width*0.78, height - height*0.02);
  }

  popMatrix();
}