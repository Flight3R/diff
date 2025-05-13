build:
	rm -rf docker-build-src
	mkdir docker-build-src
	cp -aL src/* docker-build-src/
	docker build -t compare_server_image:$(shell ./increment_version.sh) .
	rm -rf docker-build-src

tag:
	docker tag compare_server_image:$(shell cat version) 192.168.0.2:5000/compare_server_image:$(shell cat version)

push:
	docker push 192.168.0.2:5000/compare_server_image:$(shell cat version)

update:
	sed -i -r "s/compare_server_image:[0-9]+\.[0-9]+\.[0-9]+/compare_server_image:$(shell cat version)/g" compare_server_deployment.yaml

run:
	docker run -d -p 60005:8000 --name compare_server_container compare_server_image:$(shell cat version)

commit:
	git add .
	git commit -m "deployment $(shell cat version)"

prod:
	$(MAKE) build tag push update commit
