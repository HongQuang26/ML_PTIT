export const presets = [
  {id:'compact', name:'Gọn gàng', description:'Không gian vừa đủ', living_area:1000, lot_area:5000, bedrooms:2, bathrooms:1, year_built:1965},
  {id:'balanced', name:'Cân bằng', description:'Cho gia đình nhỏ', living_area:1800, lot_area:8000, bedrooms:3, bathrooms:2, year_built:1970},
  {id:'spacious', name:'Rộng rãi', description:'Thêm không gian sống', living_area:2600, lot_area:11000, bedrooms:4, bathrooms:3, year_built:1990}
];

export function applyPreset(form, id) {
  const preset = presets.find(item => item.id === id);
  if (!preset) return form;
  const {id: _id, name, description, ...values} = preset;
  return {...form, ...values};
}

export function comparePredictions(reference, current) {
  if (!reference || !current) return null;
  const difference = current.prediction - reference.prediction;
  return {difference, percent: reference.prediction > 0 ? difference / reference.prediction : null};
}
