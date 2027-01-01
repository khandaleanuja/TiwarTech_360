import { useEffect, useState } from "react";
import api from "./api.js";

// Fills a dropdown from an API. Pass url = null to skip.
export default function useOptions(url, label, filter = () => true) {
  const [options, setOptions] = useState([]);
  useEffect(() => {
    if (url) {
      api.get(url).then((res) =>
        setOptions(res.data.filter(filter).map((r) => ({ value: r.id, label: label(r) }))));
    }
  }, [url]);
  return options;
}
