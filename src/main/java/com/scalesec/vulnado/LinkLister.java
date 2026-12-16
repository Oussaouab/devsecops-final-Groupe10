package com.scalesec.vulnado;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import org.jsoup.Jsoup;
import org.jsoup.nodes.Element;

public class LinkLister {
  private static final String DIRECTORY = "http://internal_site:8080/";

  private LinkLister() {}

  static List<String> getLinks(String requested) throws IOException {
    if (!DIRECTORY.equals(requested) && !"http://internal_site".equals(requested)
        && !"http://internal_site/".equals(requested)) {
      throw new BadRequest("Only the workshop directory is available");
    }
    List<String> result = new ArrayList<>();
    for (Element link : Jsoup.connect(DIRECTORY).followRedirects(false).timeout(3000)
        .maxBodySize(65536).get().select("a[href]")) {
      result.add(link.absUrl("href"));
    }
    return result;
  }
}
