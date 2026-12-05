// 只轉接 0050 的證交所月行情，供僅能對外使用 IPv6 的 VM 查詢。
export default {
  async fetch(request) {
    const url = new URL(request.url);
    if (request.method !== "GET" || url.pathname !== "/0050") {
      return new Response("Not found", { status: 404 });
    }
    const dates = url.searchParams.getAll("date");
    if (dates.length !== 1 || !/^20[0-9]{2}(0[1-9]|1[0-2])01$/.test(dates[0])) {
      return new Response("Invalid month", { status: 400 });
    }
    const outcomes = [];
    for (const host of ["www.twse.com.tw", "wwwc.twse.com.tw"]) {
      const upstream = new URL(`https://${host}/rwd/zh/afterTrading/STOCK_DAY`);
      upstream.search = new URLSearchParams({ date: dates[0], stockNo: "0050", response: "json" });
      try {
        const result = await fetch(upstream, {
          redirect: "manual",
          headers: { "User-Agent": "ETF-Monitor/1.0", "Accept": "application/json" },
        });
        if (result.ok && result.headers.get("Content-Type")?.includes("json")) {
          return new Response(result.body, {
            headers: { "Content-Type": "application/json; charset=utf-8" },
          });
        }
        outcomes.push(String(result.status));
      } catch {
        outcomes.push("connection-error");
      }
    }
    return new Response("TWSE unavailable", {
      status: 502,
      headers: { "X-TWSE-Status": outcomes.join(",") },
    });
  },
};
