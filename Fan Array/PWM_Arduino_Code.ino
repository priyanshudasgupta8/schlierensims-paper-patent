#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

// Initialize six PCA9685 objects with different I2C addresses
Adafruit_PWMServoDriver pwm0 = Adafruit_PWMServoDriver(0x40); 
Adafruit_PWMServoDriver pwm1 = Adafruit_PWMServoDriver(0x41);
Adafruit_PWMServoDriver pwm2 = Adafruit_PWMServoDriver(0x42); 
Adafruit_PWMServoDriver pwm3 = Adafruit_PWMServoDriver(0x43);
Adafruit_PWMServoDriver pwm4 = Adafruit_PWMServoDriver(0x44); 
Adafruit_PWMServoDriver pwm5 = Adafruit_PWMServoDriver(0x45);

String inputString = "";         // A String to hold incoming data
boolean stringComplete = false;  // Whether the string is complete

// Array to store the PWM values to be applied simultaneously
int pwmValues[96] = {0}; // 6 boards * 16 channels = 96 total

void setup() {
  Serial.begin(9600);
  
  // Initialize all PCA9685 boards
  pwm0.begin();
  pwm1.begin();
  pwm2.begin();
  pwm3.begin();
  pwm4.begin();
  pwm5.begin();
  
  // Set the PWM frequency to 25 kHz for fan control on all boards
  pwm0.setPWMFreq(25000);
  pwm1.setPWMFreq(25000);
  pwm2.setPWMFreq(25000);
  pwm3.setPWMFreq(25000);
  pwm4.setPWMFreq(25000);
  pwm5.setPWMFreq(25000);
  
  // Optional: Adjust I2C speed for better communication
  Wire.setClock(400000);  // Set I2C frequency to 400kHz

  // Initialize all fans to off
  for (uint8_t channel = 0; channel < 16; channel++) {
    pwm0.setPWM(channel, 0, 0);
    pwm1.setPWM(channel, 0, 0);
    pwm2.setPWM(channel, 0, 0);
    pwm3.setPWM(channel, 0, 0);
    pwm4.setPWM(channel, 0, 0);
    pwm5.setPWM(channel, 0, 0);
  }
}

void loop() {
  // Serial Event will be called automatically when data is received
  if (stringComplete) {
    // Remove start '<' and end '>' markers
    inputString = inputString.substring(1, inputString.length() - 1);

    // Split the inputString by ';' to get each fan's data
    int lastIndex = 0;
    int index = inputString.indexOf(';');
    while (index != -1) {
      String fanData = inputString.substring(lastIndex, index);
      processFanData(fanData);
      lastIndex = index + 1;
      index = inputString.indexOf(';', lastIndex);
    }

    // Process the last piece (if any)
    if (lastIndex < inputString.length()) {
      String fanData = inputString.substring(lastIndex);
      processFanData(fanData);
    }

    // Now apply all PWM values simultaneously
    applyPwmValues();

    // Clear the string for the next data
    inputString = "";
    stringComplete = false;
  }
}

void processFanData(String data) {
  int commaIndex = data.indexOf(',');
  if (commaIndex != -1) {
    int boxNumber = data.substring(0, commaIndex).toInt();
    int speedValue = data.substring(commaIndex + 1).toInt();

    // Map speed from 0-255 to 0-4095
    int pwmValue = map(speedValue, 0, 255, 0, 4095);

    // Store the PWM value in the corresponding position in the array
    int arrayIndex = boxNumber - 1; // Convert 1-based box number to 0-based array index
    pwmValues[arrayIndex] = pwmValue;

    // Debug prints
    Serial.print("Box Number: ");
    Serial.print(boxNumber);
    Serial.print(" | PWM Value: ");
    Serial.println(pwmValue);
  } else {
    Serial.println("Invalid data format received.");
  }
}

void applyPwmValues() {
  for (int i = 0; i < 16; i++) {
    pwm0.setPWM(i, 0, pwmValues[i]);
    pwm1.setPWM(i, 0, pwmValues[i + 16]);
    pwm2.setPWM(i, 0, pwmValues[i + 32]);
    pwm3.setPWM(i, 0, pwmValues[i + 48]);
    pwm4.setPWM(i, 0, pwmValues[i + 64]);
    pwm5.setPWM(i, 0, pwmValues[i + 80]);
  }
}

// This function is automatically called when data is received
void serialEvent() {
  while (Serial.available()) {
    char inChar = (char)Serial.read();
    inputString += inChar;
    // Check for end marker '>'
    if (inChar == '>') {
      stringComplete = true;
    }
  }
}
