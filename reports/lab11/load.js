import http from 'k6/http';
import {check} from 'k6';
export const options={vus:5,duration:'30s',thresholds:{http_req_duration:['p(95)<1000'],http_req_failed:['rate<0.01']}};
export default function(){check(http.get('http://127.0.0.1:5000/health'),{'HTTP 200':r=>r.status===200});}
