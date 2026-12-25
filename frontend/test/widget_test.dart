// This is a basic Flutter widget test.
//
// To perform an interaction with a widget in your test, use the WidgetTester
// utility in the flutter_test package. For example, you can send tap and scroll
// gestures. You can also use WidgetTester to find child widgets in the widget
// tree, read text, and verify that the values of widget properties are correct.

import 'package:flutter_test/flutter_test.dart';

import 'package:classroom_minutes/main.dart';

void main() {
  testWidgets('LectureScribe application renders', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    await tester.pumpWidget(const MyApp());
    await tester.pump();

    // Verify that the app displays the correct initial text.
    expect(find.text('LectureScribe'), findsOneWidget);
    expect(find.text('Tap to select audio file'), findsOneWidget);
  });
}
