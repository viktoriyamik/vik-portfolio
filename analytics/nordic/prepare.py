"""Build the common Nordic series from the OWID Energy Data release."""
import csv,sys
keys='electricity_generation renewables_electricity nuclear_electricity fossil_electricity wind_electricity solar_electricity hydro_electricity carbon_intensity_elec'.split()
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('Country,Year,Generation,Renewables,Nuclear,Fossil,Wind,Solar,Hydro,Intensity'.split(','))
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8')):
 if r['iso_code'] in ['FIN','SWE','DNK','NOR','ISL'] and 2010<=int(r['year'])<=2024:
    w.writerow([r['country'],r['year']]+[r[k] for k in keys])
