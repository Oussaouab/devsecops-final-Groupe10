package com.scalesec.vulnado;

import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Base64;
import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.PBEKeySpec;

final class PasswordHash {
  private static final SecureRandom RANDOM = new SecureRandom();
  private static final int ITERATIONS = 600_000;
  private static final String PREFIX = "pbkdf2-sha256$600000$";
  private static final int MAX_PASSWORD_LENGTH = 128;
  private static final byte[] DUMMY_SALT = new byte[16];
  private static final byte[] DUMMY_HASH = new byte[32];

  private PasswordHash() {}

  static String create(String password) {
    if (password == null || password.length() < 12 || password.length() > MAX_PASSWORD_LENGTH) {
      throw new IllegalArgumentException("Use a password between 12 and 128 characters");
    }
    byte[] salt = new byte[16];
    RANDOM.nextBytes(salt);
    return PREFIX + Base64.getEncoder().encodeToString(salt) + "$"
        + Base64.getEncoder().encodeToString(derive(password, salt));
  }

  static boolean matches(String password, String stored) {
    if (password == null || password.isEmpty() || password.length() > MAX_PASSWORD_LENGTH) {
      return false;
    }
    byte[] salt = DUMMY_SALT;
    byte[] hash = DUMMY_HASH;
    boolean supported = false;
    if (stored != null && stored.startsWith(PREFIX)) {
      String[] parts = stored.substring(PREFIX.length()).split("\\$", -1);
      if (parts.length == 2) {
        try {
          byte[] decodedSalt = Base64.getDecoder().decode(parts[0]);
          byte[] decodedHash = Base64.getDecoder().decode(parts[1]);
          if (decodedSalt.length == 16 && decodedHash.length == 32) {
            salt = decodedSalt;
            hash = decodedHash;
            supported = true;
          }
        } catch (IllegalArgumentException invalidEncoding) {
          // Treat malformed hashes like missing credentials.
        }
      }
    }
    boolean equal = MessageDigest.isEqual(derive(password, salt), hash);
    return supported && equal;
  }

  private static byte[] derive(String password, byte[] salt) {
    PBEKeySpec spec = new PBEKeySpec(password.toCharArray(), salt, ITERATIONS, 256);
    try {
      return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).getEncoded();
    } catch (GeneralSecurityException e) {
      throw new IllegalStateException("Password hashing is unavailable", e);
    } finally {
      spec.clearPassword();
    }
  }
}
