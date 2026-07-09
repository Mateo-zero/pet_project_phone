FROM ubuntu:22.04

WORKDIR /home/vboxuser

COPY ./pet_project_phone ./pet_project_phone

RUN apt install python3 python3-openpyxl python3-requests -y

CMD ["python3 pet_project_phone.py"]
