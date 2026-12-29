import 'package:aquarium_app/stil.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('Signalstufen wie include/empfang.h', () {
    expect([-60, -61, -75, -76].map(signalStufe), [3, 2, 2, 1]);
    expect([null, 0, -127].map(signalStufe), [0, 0, 0]);
    expect(signalText(-59.0), '-59 dBm, sehr gut');
    expect(signalText(null), 'keine Daten');
    expect([ueberWlan({'weg': 'wlan'}), ueberWlan({'weg': 'funk'}), ueberWlan({})], [true, false, false]);
  });
}
