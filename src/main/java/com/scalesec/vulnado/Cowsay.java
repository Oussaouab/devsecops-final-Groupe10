package com.scalesec.vulnado;

import java.util.Arrays;

public class Cowsay {
  private Cowsay() {}

  public static String run(String input) {
    if (input.length() > 200) {
      throw new BadRequest("Use at most 200 characters");
    }
    String message = input.replaceAll("\\p{Cntrl}", " ");
    char[] border = new char[message.length() + 2];
    Arrays.fill(border, '-');
    return " " + new String(border) + "\n< " + message + " >\n " + new String(border)
        + "\n   \\   ^__^\n    \\  (oo)\\_______\n       (__)\\       )\\/\\\n           ||----w |\n           ||     ||\n";
  }
}
