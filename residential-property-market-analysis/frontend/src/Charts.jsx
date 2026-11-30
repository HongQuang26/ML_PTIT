import React from 'react';
import {ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, BarChart, Bar} from 'recharts';
const usd = n => new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0}).format(n);
export default function Charts({kind,data}){
  return <ResponsiveContainer width="100%" height="100%">{kind==='yearly'?<LineChart data={data} margin={{top:15,right:15,bottom:5,left:25}}><CartesianGrid vertical={false} stroke="#e8efec"/><XAxis dataKey="year" tickLine={false} axisLine={false}/><YAxis tickFormatter={v=>`$${Math.round(v/1000)}k`} tickLine={false} axisLine={false}/><Tooltip formatter={v=>usd(v)}/><Line type="monotone" dataKey="median" name="Giá trung vị" stroke="#137b6b" strokeWidth={3} dot={{r:4}}/></LineChart>:<BarChart data={data} layout="vertical" margin={{left:30,right:20}}><CartesianGrid horizontal={false} stroke="#edf1ef"/><XAxis type="number" tickFormatter={v=>`${Math.round(v/1000)}k`}/><YAxis type="category" dataKey="feature" width={120} tick={{fontSize:11}}/><Tooltip formatter={v=>usd(v)}/><Bar dataKey="importance" name="Tăng MAE" fill="#167d6c" radius={[0,4,4,0]}/></BarChart>}</ResponsiveContainer>;
}
