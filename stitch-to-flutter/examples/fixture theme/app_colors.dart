// Synthetic values only; not from Literie Royale.
class DemoColors {
  static const Color primary = Color(0xFF11243A);
  static const Color aliasColor = primary;
  static const Color surface = Color(0xFFFFFFFF);
  static final Color dynamicColor = Theme.of(context).colorScheme.primary;
}
class DemoTokens {
  static const double gap = 12;
  static const double radius = 12;
  static const TextStyle body = TextStyle(fontSize: 16, fontWeight: FontWeight.w500);
  static final ThemeData light = ThemeData(colorScheme: ColorScheme.light());
}
