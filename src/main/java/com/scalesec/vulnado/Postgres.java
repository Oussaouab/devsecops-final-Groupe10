package com.scalesec.vulnado;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.UUID;

public class Postgres {
  private Postgres() {}

  public static Connection connection() throws SQLException {
    String url = "jdbc:postgresql://" + System.getenv("PGHOST") + "/" + System.getenv("PGDATABASE");
    return DriverManager.getConnection(url, System.getenv("PGUSER"), System.getenv("PGPASSWORD"));
  }

  public static void setup() {
    try (Connection connection = connection()) {
      connection.setAutoCommit(false);
      try (Statement schema = connection.createStatement()) {
        schema.executeUpdate("CREATE TABLE IF NOT EXISTS users(user_id VARCHAR(36) PRIMARY KEY, "
            + "username VARCHAR(50) UNIQUE NOT NULL, password TEXT NOT NULL, "
            + "created_on TIMESTAMP NOT NULL, last_login TIMESTAMP)");
        schema.executeUpdate("ALTER TABLE users ALTER COLUMN password TYPE TEXT");
        schema.executeUpdate("CREATE TABLE IF NOT EXISTS comments(id VARCHAR(36) PRIMARY KEY, "
            + "username VARCHAR(36), body VARCHAR(500), created_on TIMESTAMP NOT NULL)");
        schema.executeUpdate("UPDATE users SET password = 'disabled' WHERE password ~ '^[0-9a-f]{32}$'");
      }

      String password = System.getenv("VULNADO_DEMO_PASSWORD");
      if (password != null && !password.isEmpty()) {
        try (PreparedStatement seed = connection.prepareStatement(
            "INSERT INTO users (user_id, username, password, created_on) VALUES (?, ?, ?, current_timestamp) "
                + "ON CONFLICT (username) DO UPDATE SET password = EXCLUDED.password "
                + "WHERE users.password = 'disabled'")) {
          seed.setString(1, UUID.randomUUID().toString());
          seed.setString(2, "rick");
          seed.setString(3, PasswordHash.create(password));
          seed.executeUpdate();
        }
      }
      connection.commit();
    } catch (SQLException e) {
      throw new IllegalStateException("Database initialization failed", e);
    }
  }
}
