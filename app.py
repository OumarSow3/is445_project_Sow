import pandas as pd
import altair as alt
import streamlit as st
from PIL import Image

st.title('Education and Population in Senegal')
st.caption('using data from the World Bank')
st.caption('by Oumar Sow')

st.cache_data
def load_data():
  df_temp = pd.read_csv("API_SEN_DS2_en_csv_v2_50597.csv", skiprows=4)
  df =  df_temp.drop(columns = ['Country Code', 'Country Name', 'Indicator Code'])

  pop_df = df[df['Indicator Name'].str.contains('population', case=False, na=False)]
  edu_df = df[df['Indicator Name'].str.contains('education', case=False, na=False)]

  df_rotated = df.set_index("Indicator Name").T.reset_index()
  df_rotated['year'] = df_rotated['index']

  df_pop_an = df_rotated[['Population, total',
                       'Population ages 0-14, female',
                        'Population ages 15-64, female',
                        'Population, female',
                       'Population ages 65 and above, female',
                        'Population ages 0-14, total',
                        'Population ages 15-64, total',
                        'Population ages 65 and above, total',
                        'Population, male',
                        'Population ages 0-14, male',
                        'Population ages 15-64, male',
                        'Population ages 65 and above, male', 'year']]

  df_edu_an = df_rotated[["Educational attainment, at least completed short-cycle tertiary, population 25+, male (%) (cumulative)",
                        "Educational attainment, Doctoral or equivalent, population 25+, male (%) (cumulative)",
                        "Educational attainment, at least Bachelor's or equivalent, population 25+, male (%) (cumulative)",
                        "Educational attainment, at least completed lower secondary, population 25+, male (%) (cumulative)",
                        "Educational attainment, at least completed post-secondary, population 25+, male (%) (cumulative)",
                        "Educational attainment, at least Master's or equivalent, population 25+, male (%) (cumulative)",
                        "Educational attainment, at least completed upper secondary, population 25+, male (%) (cumulative)",
                        "Educational attainment, at least completed primary, population 25+ years, male (%) (cumulative)",
                        "Educational attainment, at least Master's or equivalent, population 25+, female (%) (cumulative)",
                        "Educational attainment, at least Bachelor's or equivalent, population 25+, female (%) (cumulative)",
                        "Educational attainment, Doctoral or equivalent, population 25+, female (%) (cumulative)",
                        "Educational attainment, at least completed short-cycle tertiary, population 25+, female (%) (cumulative)",
                        "Educational attainment, at least completed upper secondary, population 25+, female (%) (cumulative)",
                        "Educational attainment, at least completed primary, population 25+ years, female (%) (cumulative)",
                        "Educational attainment, at least completed lower secondary, population 25+, female (%) (cumulative)",
                        "Educational attainment, at least completed post-secondary, population 25+, female (%) (cumulative)",
                        "Educational attainment, at least Bachelor's or equivalent, population 25+, total (%) (cumulative)",
                        "Educational attainment, at least Master's or equivalent, population 25+, total (%) (cumulative)",
                        "Educational attainment, Doctoral or equivalent, population 25+, total (%) (cumulative)",
                        "Educational attainment, at least completed post-secondary, population 25+, total (%) (cumulative)",
                        "Educational attainment, at least completed lower secondary, population 25+, total (%) (cumulative)",
                        "Educational attainment, at least completed upper secondary, population 25+, total (%) (cumulative)",
                        "Educational attainment, at least completed primary, population 25+ years, total (%) (cumulative)",
                        "Educational attainment, at least completed short-cycle tertiary, population 25+, total (%) (cumulative)", 'year']]

  df_pop_melt = df_pop_an.melt(id_vars=['year'], var_name='column', value_name='value')
  df_edu_melt = df_edu_an.melt(id_vars=['year'], var_name='column', value_name='value')

  df_pop_melt['Gender'] = (df_pop_melt['column'].str.extract(r"(?i)\b(male|female|total)\b")[0].str.title())
  df_edu_melt['Gender'] = (df_edu_melt['column'].str.extract(r"(?i)\b(male|female|total)\b")[0].str.title())

  df_pop_melt['Age Group'] = (df_pop_melt['column'].str.replace(r",\s*(male|female|total)$", " ", case=False, regex=True))
  df_edu_melt['EduLevel'] = (df_edu_melt['column'].str.split(",").str[1].str.strip())

  df_edu_melt = df_edu_melt.dropna()
  df_pop_melt = df_pop_melt.dropna()
  return df_pop_melt, df_edu_melt

df_pop_melt, df_edu_melt = load_data()

gender_select = alt.selection_point(fields=['Gender'], value=[{'Gender': 'Total'}], 
                                    bind=alt.binding_radio(options=['Total', 'Male', 'Female']), name='') 
                                

pop_select = alt.selection_point(fields=['Age Group'], bind='legend', toggle=True, name = 'Population_Selection')
edu_select = alt.selection_point(fields=['EduLevel'], bind='legend', toggle=True, name = 'Education_Selection')

pop_plot = alt.Chart(df_pop_melt).mark_line().encode(
    x=alt.X('year:O', title='Year'),
    y=alt.Y('value:Q', title='Population'),
    color=alt.Color('Age Group:N'),
    opacity=alt.condition(pop_select, alt.value(1), alt.value(0.05)),
    tooltip=['year', 'Age Group','Gender', 'value']
    ).add_params(gender_select, pop_select).transform_filter(gender_select).properties(title='Population by Gender', width=800, height=400)


edu_plot = alt.Chart(df_edu_melt).mark_line().encode(
    x=alt.X('year:O', title='Year'),
    y=alt.Y('value:Q', title='Educational Attainment(%)'),
    color=alt.Color('EduLevel:N', title='Education Level'),
    opacity=alt.condition(edu_select, alt.value(1), alt.value(0.05)),
    tooltip=['year', 'EduLevel', 'Gender', 'value']
    ).add_params(edu_select).transform_filter(gender_select).properties(title='Educational Attainment by Gender', width=800, height=400)

plot_1 = (pop_plot & edu_plot).resolve_scale(color='independent').resolve_legend(color='independent')

st.header('Population and Educational Attainment in Senegal')
st.altair_chart(plot_1)

st.write(""" 
This graph shows the population trends of Senegal from 1960 to 2025. It can display either the total population, male population or female population. The lines on the graph show the overall
population for the gender (population), ages 0-14, 15-64 and 65+. The second plot showcases what level of education citizens of Senegal have who are over the age of 25. Each line is broken 
up by education level for Doctorate, Bachelor's, Master's, elementary (grades K-5), lower secondary (grades 6-9), post-secondary (any education after high school), short-cycle tertiary 
(shorter bachelor's education for faster entry into the workforce) and upper secondary (grades 10-12). Each line indicates what percent of the population attained a given level of education. 
By toggling gender for the population graph, it also changes which gender is being presented for the second. This showcases how gender can differ across the different types of education, as 
well as the overall population in Senegal, and lets you see how much they have changed.
""")

st.header('Education in America by the United States Census')
st.image('graphic-education-over-25.jpg')
st.caption('United States Census link:(https://www.census.gov/library/visualizations/2017/comm/americas-education.html)')
st.write("""
This graph highlights the educational attainment in the United States, with each color representing a different level of education. It was taken from the United States Census.
Grey is for having less than a high school degree, blue is for having a high school degree, and orange is for having at least a Bachelor's degree. The more of a color as the 
years increase moving left to right, shows a general increase, while less of a color means a decrease. From this, we can tell that more people completed high school and got 
Bachelor's degrees, since the color increases from left to right. On the right hand side, numbers of the graph indicate what percent of each of the three groups were present 
in 2017. We can see 10.4% had less than a high school degree, 55.4% had a high school degree, and 34.2% had at least a Bachelor's degree. Overall, it shows that many more 
people in the United States were able to complete high school than in Senegal.
""")

image2 = Image.open('Chart 1.png')
image2

st.header('Education in Regions Across the World')
st.image('Chart 1.png')
st.caption('From African Futures (link:https://futures.issafrica.org/thematic/06-education/#01-introduction)')
st.write("""
This second graph looks at what percent of people in different regions attained different levels of education. Focusing on Sub-Saharan Africa, North Africa, South 
America and South Asia, it compares them to the rest of the world. It is taken from African Futures. Each color is for a different level of education. The darker 
shade is for the enrollment rate, counting everyone who enrolls at a school, including students that enroll late or repeat a grade and can go over 100%, and the 
lighter shade is for completion. Blue is for primary school (grades K-5), green is for lower-secondary (grades 6-9), orange is for upper secondary (grades 10-12),
and grey is for tertiary (education after 12th grade). Each bar measures the percent of kids that enrolled or completed a level, with the percent viewable on the
left, with the higher the bar, the more students enrolled or completed the education level.
""")
